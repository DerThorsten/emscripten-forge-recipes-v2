# python

## Known issues

- **Python 3.15 warns at every start** when `lib/python3.15/lib-dynload` does
  not exist; embedders must create it.

## Upstream

- [ ] **CPython**: the emscripten trampoline in threads (`python/patches`
  0017, 0019).

## Changes

- **python-dev**: exports `python_abi` like `python` does. Run exports are not
  transitive, so a recipe with only `python-dev` in host got no pin.
- **python**: one recipe builds every Python version listed under `python` in
  `variant.yaml` (3.14 and 3.15); version, checksum and patches are chosen
  per entry. Nothing in the scripts names a version anymore (`build.sh`
  defaulted to 3.14, the test scripts had `python3.14` paths).
- **python**: libmpdec and expat come from the packages `mpdecimal-static`
  and `libexpat-static` instead of CPython's bundled copies (rule: prefer the
  system library; the bundled libmpdec is removed in 3.16).
  `libpython-static` depends on both; `lib/pythonX.Y/static/libmpdec.a` and
  `libexpat.a` are gone, embedders link `lib/libmpdec.a` and
  `lib/libexpat.a`. HACL* stays bundled (no standalone library).
- **python**: patches `0008`, `0009`, `0010` deleted. `0008` and `0010` were
  commented out; `0009` patched a script the build never runs.
- **python** (wasm64): configured with upstream's emscripten `config.site`
  (the wasm32 one). Before, wasm64 got an empty file, so none of upstream's
  "this does not work on emscripten" settings applied.
- **python** (3.15): new patch `3.15/0018` exports
  `_Py_emscripten_signal_clock` from libpython (`EMSCRIPTEN_KEEPALIVE`);
  `_testinternalcapi` reads it and failed to load as a side module.
- **python**: `libpython-static` and `python-dev` pin their sibling packages
  by version and build (`same_build` in `recipe.yaml`), not with
  `pin_subpackage`: with two Python versions in one recipe, rattler-build
  0.81 resolved `pin_subpackage('python')` there to the other version's build.
- **python**: removed the `pyjs >=6` run constraint of pull request 8716; it
  protected pyjs builds that do not exist on this channel. Removed a stale
  comment about `-sUSE_PTHREADS=0`.
- **python** (build 12), with threads: the wasm-gc call trampoline is now
  used there too (it was the JS trampoline, which breaks JSPI). Two causes:
  its module did not link against a shared memory (`build.sh` links it with
  `--shared-memory`), and only the main thread had it in its function table
  (patch 0019: every worker puts it at the same index and takes that index
  out of its free table slots, or a ctypes callback goes over it). The tests
  require the wasm-gc trampoline in both flavors now.
- **python** (build 14): new output **`libpython`**: `lib/libpythonX.Y.so`,
  all of `libpythonX.Y.a` and the static libraries it needs linked as one
  emscripten side module (`-sSIDE_MODULE=1`, in `build.sh`). A main module
  without Python loads it with `dlopen` and finds the C API with `dlsym`
  (R's reticulate, see below). It pins `python` of the same build exactly;
  it is not part of `python` or `libpython-static`. `libpython_shared.c` is
  linked into the `.so` only: a hidden copy of musl's `__default_guardsize`
  (`ceval.c` reads it; a side module cannot import a hidden symbol of the
  main module's C library), and an `ioctl()` that calls CPython's own
  `__syscall_ioctl` (it accepts `FIOCLEX`; with the C library in the main
  module CPython's function was never called and no file could be opened).
  It is linked with `-mno-extended-const`: on wasm64 emscripten turns the
  extended-const feature on, the linker then writes several data segments,
  and Binaryen (`wasm-opt --post-emscripten`) stops with "Segment data not
  found between symbols __start_em_lib_deps ..." for any side module that
  has `EM_JS_DEPS` (5 lines of C reproduce it; not reported upstream yet).
  CPython's `__syscall_umask` / `__syscall_getuid32` are not used in the
  `.so` either, on purpose: `os.getuid()` and `os.umask()` say what the main
  module's C library says, the same as for the program that loaded Python.
  The main module must be linked like R's: `-sMAIN_MODULE=1`, wasm
  exceptions and wasm longjmp, a stack of some MB, libc++. Test
  (`libpython_test/`): a C main module without Python, with R's link flags,
  loads the library and runs Python scripts in node (trampoline calls with a
  mismatched signature into the main module, files and ioctl, ctypes with a
  callback, sqlite3 as a side module of the side module's Python; with
  threads: trampoline calls and ctypes callbacks in threads).
- **python** (build 14), call trampoline: patches `0017` (robust setup),
  `0019` (threads) and `0014` (wasm64) are replaced by one,
  `0017-emscripten-trampoline-static-and-shared-libpython.patch`, used by the
  static and the shared library. The dynamic linker evaluates an EM_JS
  function of a side module as `(args) => BODY`, so JS after the body (as
  upstream has it: a second function and `addOnPreRun`) cannot be loaded, and
  one EM_JS function cannot call another by name. Now the setup is a C
  constructor that calls one plain EM_JS function, also once per thread
  (what `0019` did); the bytes of the trampoline module are a C array
  (patch `0020`, for `prepare_external_wasm.py`; a copy in `patches/3.15`
  because the file moved) instead of a second EM_JS function. Nothing is
  exported for it any more (`_PyEM_SetTrampoline` is gone).
- **python** (build 15): `libpython-static` installs its licenses into
  `share/licenses/libpython-static`; every output ships the licenses of the
  static libraries (`license_file`). `build.sh` saves these for the outputs,
  which do not see its host environment. `libpython-static` pins its
  libraries as wide as `variant.yaml` does.
