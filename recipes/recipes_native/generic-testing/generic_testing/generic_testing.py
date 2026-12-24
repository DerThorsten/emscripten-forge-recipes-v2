import sys
import os
from pathlib import Path
import json
import subprocess
import re

from .check_lib import check_lib, run_llvm_readobj, threaded_parts



def is_wasmish(file_path):
    # use llvm-readobj to check if the file is a shared library
    output = run_llvm_readobj(file_path, "-h")
    return "Format: WASM" in output

def is_archive(file_path):
    with open(file_path, "rb") as f:
        return f.read(8) == b"!<arch>\n"

def per_file_test(file_path, arch, allow_pthread):

    if file_path.name.lower().endswith(("configversion.cmake", "config-version.cmake")):
        match = re.search(r'if\(NOT CMAKE_SIZEOF_VOID_P STREQUAL "([48])"\)', file_path.read_text())
        expected = "8" if arch == "emscripten-wasm64" else "4"
        if match and match.group(1) != expected:
            print(f"Error: {file_path} checks for {match.group(1)}-byte pointers; expected {expected}")
            sys.exit(1)

    # do somewhat elaborate checks for libraries and 
    # shared libraries
    if str(file_path).endswith(".so") or (
            str(file_path).endswith(".a") and is_archive(file_path)):
        check_lib(file_path, arch, allow_pthread)

    # we disallow versioned shared libraries, e.g. libfoo.so.1.2.3, 
    # because they are problematic.
    # to avoid false positives, we will use llvm-readobj to check if a file
    # might be a shared library, ie is wasm-ish
    if ".so." in str(file_path) and is_wasmish(file_path):
        print(f"""Error: {file_path} looks like it is a versioned shared library, which is not allowed""")
        sys.exit(1)
            

def load_pkg_meta(prefix, pkg_name, pkg_version, pkg_bld_str):
    conda_meta_dir = prefix / "conda-meta"
    fname = conda_meta_dir / f"{pkg_name}-{pkg_version}-{pkg_bld_str}.json"

    if not fname.exists():
        print(f"Error: {fname} does not exist")
        sys.exit(1)

    with open(fname) as f:
        pkg_meta = json.load(f)

    return pkg_meta



# this is the entry point for the generic testing package
def generic_testing(pkg_name, pkg_version, pkg_bld_str, arch, allow_pthread):

    prefix = Path(os.environ["PREFIX"])
    if not prefix.exists():
        print(f"Error: PREFIX {prefix} does not exist")
        sys.exit(1)

    pkg_meta = load_pkg_meta(prefix, pkg_name, pkg_version, pkg_bld_str)

    files = pkg_meta.get("files", [])

    # the threaded flavor may use pthreads; the flavor is the build string of the pin
    if any(d.split()[0] == "emscripten-abi" and "pthreads" in d for d in pkg_meta.get("depends", [])):
        allow_pthread = True

    # run per-file tests
    for f in files:
        path = prefix / f
        per_file_test(path, arch, allow_pthread)

    check_abi_pin(pkg_meta, [prefix / f for f in files])
    check_python_abi_pin(pkg_meta)


def check_python_abi_pin(pkg_meta):
    """A wasm package that depends on python must also depend on python_abi.

    The pin comes from the run export of `python` (and python-dev); it is
    missing when the recipe has python only in `run`, not in `host`.
    """
    depends = {d.split()[0]: d for d in pkg_meta.get("depends", [])}
    own = pkg_meta.get("name", "")
    if "python" in depends and "python_abi" not in depends and not own.startswith("python"):
        print("Error: package depends on python but not on python_abi; "
              "add `python` to the host requirements so its run export applies")
        sys.exit(1)

    # A package that installs into lib/pythonX.Y/site-packages is a package
    # for that Python, whatever its requirements say: it must be pinned to it
    # and name it in its build string (same rules as `emforge verify`).
    build = pkg_meta.get("build", "")
    versions = {m[1] for f in pkg_meta.get("files", [])
                if (m := re.match(r"lib/python(\d\.\d+)/site-packages/", f))}
    for version in sorted(versions):
        tag = version.replace(".", "")
        if "cp" + tag not in depends.get("python_abi", ""):
            print(f"Error: package installs into lib/python{version}/site-packages but does not "
                  f"depend on `python_abi {version}.* *_cp{tag}`; add `python` (or python-dev) "
                  "to the host requirements so its run export applies")
            sys.exit(1)
        if "py" + tag not in build and "cp" + tag not in build:
            print(f"Error: package installs into lib/python{version}/site-packages but its build "
                  f"string {build} does not name that Python")
            sys.exit(1)


def is_compiled(file_path):
    # (a file named *.a that is no archive is not a library: a text file)
    return str(file_path).endswith((".so", ".wasm", ".o")) or (
        str(file_path).endswith(".a") and is_archive(file_path))


def check_abi_pin(pkg_meta, paths):
    """A package with compiled files must depend on exactly one emscripten-abi.

    The pin comes from the run export of the compiler package; it carries the
    ABI version and the flavor (nothreads / pthreads), see the emscripten-abi package.
    """
    pins = [d for d in pkg_meta.get("depends", []) if d.split()[0] == "emscripten-abi"]
    compiled = [p for p in paths if is_compiled(p)]
    if compiled and len(pins) != 1:
        print(f"Error: package has compiled files (e.g. {compiled[0]}) and needs exactly one "
              f"emscripten-abi dependency, but has: {pins or 'none'}. "
              "Use ${{ compiler('c') }} in the build requirements; do not pin it by hand.")
        sys.exit(1)
    if pins and not compiled:
        print(f"Warning: package has no compiled files but depends on {pins[0]}; "
              "if it is header-only, ignore the emscripten-abi run export")
    if not compiled:
        return

    # The flavor in the pin must match how the files were compiled. The
    # `nothreads` direction is check_no_threads (per file, above); here: a
    # package pinned to `pthreads` must really be compiled with -pthread.
    libs = [p for p in compiled if str(p).endswith((".a", ".so"))]
    if "pthreads" in pins[0] and libs and not any(threaded_parts(p) for p in libs):
        print(f"Error: package is pinned to {pins[0]} but no library was compiled with -pthread; "
              "the build did not use the flags of the emscripten-mt compiler package")
        sys.exit(1)
