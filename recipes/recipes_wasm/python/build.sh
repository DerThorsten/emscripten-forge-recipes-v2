#!/bin/bash
# Flat build script for CPython (emscripten-wasm32 / emscripten-wasm64)
# Consolidates former build.sh + Makefile + Makefile.envs into one script.
# No Makefile is invoked; every step is sequential bash.

set -euxo pipefail

# Specific variables for cross-compilation
if [[ "$target_platform" == "emscripten-wasm32" ]]; then
    export WASM_BITNESS=32
elif [[ "$target_platform" == "emscripten-wasm64" ]]; then
    export WASM_BITNESS=64
else
    echo "Unsupported target_platform: $target_platform"
    exit 1
fi






# ---------------------------------------------------------------------------
# Version / platform
# ---------------------------------------------------------------------------
# PYVERSION comes from the recipe (a staging build has no PKG_VERSION); the
# recipe builds several Python versions (see `python` in variant.yaml),
# nothing here names one.
export PKG_VERSION="${PYVERSION:?the recipe sets PYVERSION}"

# Parse major.minor.micro (handles a/b/rc suffixes the same way Makefile.envs did)
version_tmp="${PYVERSION#v}"
version_tmp="${version_tmp//a/ }"
version_tmp="${version_tmp//b/ }"
version_tmp="${version_tmp//r/ }"
# shellcheck disable=SC2086
set -- ${version_tmp//./ }
export PYMAJOR="${1}"
export PYMINOR="${2}"
export PYMICRO="${3:-0}"
export PYSTABLEVERSION="${PYMAJOR}.${PYMINOR}.${PYMICRO}"
export PY_VERSION="${PYMAJOR}.${PYMINOR}"

export PLATFORM_TRIPLET=wasm${WASM_BITNESS}-emscripten
export CPYTHON_ABI_FLAGS="${CPYTHON_ABI_FLAGS:-}"
export SYSCONFIG_NAME="_sysconfigdata_${CPYTHON_ABI_FLAGS}_emscripten_${PLATFORM_TRIPLET}"

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT="$(pwd)"
export BUILD="${ROOT}/build/${PKG_VERSION}/Python-${PKG_VERSION}"
# Do NOT export INSTALL. Python's Makefile uses $(INSTALL) as the install
# *program* (e.g. /usr/bin/install). Exporting INSTALL=$PREFIX makes
# inclinstall/libinstall try to execute the prefix directory
# ("$PREFIX: is a directory", exit 126).
export SYSCONFIGDATA_DIR="${PREFIX}/sysconfigdata"
LIB="libpython${PYMAJOR}.${PYMINOR}${CPYTHON_ABI_FLAGS}.a"

# Host Python used for cross-build helpers / sysconfig generation
HOSTPYTHONROOT="$(python${PYMAJOR}.${PYMINOR} -c 'import sys; print(sys.prefix)')"
export HOSTPYTHONROOT
export HOSTPYTHON="${HOSTPYTHONROOT}/bin/python${PYMAJOR}.${PYMINOR}"



# ---------------------------------------------------------------------------
# Compiler flags (only what is needed to build CPython itself)
# ---------------------------------------------------------------------------
export OPTFLAGS="${OPTFLAGS:--O2}"
export DBGFLAGS="${DBGFLAGS:--g0}"
export EXTRA_CFLAGS="${EXTRA_CFLAGS:-}"

# A debug build of the interpreter, only on request: PYTHON_DEBUG_BUILD=1.
# (These flags come after OPTFLAGS in CFLAGS_BASE below, and the last -O
# wins: they turn optimization off. Until build 13 they were always on, which
# made every embedder's python an -O0 build; pure-Python code in pyjs was
# measurably slower than in pyodide.)
if [[ "${PYTHON_DEBUG_BUILD:-0}" == "1" ]]; then
  export EXTRA_CFLAGS="${EXTRA_CFLAGS} -O0 -g3 -gsource-map"
fi

# Link-time optimization of the interpreter (CPython's --with-lto, see the
# configure call). PYTHON_LTO=0 turns it off. It needs llvm-ar; emscripten's
# is emar. The objects in libpythonX.Y.a are LLVM bitcode then: an embedder
# linking it (pyjs, xeus-python) must use the same emscripten version, which
# the pinned compiler of this channel ensures. Extension modules built against
# this python are not affected (the LTO flags are in CFLAGS_NODIST, which is
# not passed on to them). generic-testing >= 0.4 accepts bitcode in static
# libraries and checks its target (wasm32 / wasm64) instead.
if [[ "${PYTHON_LTO:-1}" == "1" ]]; then
  # (plain --with-lto: for emcc CPython's configure accepts no LTO variant
  # like =full / =thin)
  LTO_ARGS="--with-lto"
else
  LTO_ARGS=""
fi


export CFLAGS_BASE="${OPTFLAGS} ${DBGFLAGS} -fPIC -fwasm-exceptions -sSUPPORT_LONGJMP ${EXTRA_CFLAGS}"
export PYTHON_CFLAGS="${CFLAGS_BASE} -DPY_CALL_TRAMPOLINE"

# Threaded flavor (compiler emscripten-mt: -pthread in EMCC_CFLAGS)
THREAD_ARGS=""
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
  THREAD_ARGS="--enable-wasm-pthreads"
fi

# ---------------------------------------------------------------------------
# Layout prefix dirs
# ---------------------------------------------------------------------------
mkdir -p "${PREFIX}/include"
mkdir -p "${PREFIX}/lib"
mkdir -p "${PREFIX}/bin"
mkdir -p "${PREFIX}/etc/conda"
mkdir -p "${SYSCONFIGDATA_DIR}"
mkdir -p "${BUILD}"

# ---------------------------------------------------------------------------
# Relocate upstream Python source tree into ${BUILD}
# (source is unpacked in the work directory by the recipe)
# ---------------------------------------------------------------------------
mv Makefile.pre.in README.rst aclocal.m4 config.guess config.sub \
   pyconfig.h.in install-sh configure.ac \
   Doc Grammar Include LICENSE Lib Mac Misc Modules Objects \
   PC PCbuild Parser Programs Python Tools configure \
   "${BUILD}/"
# Python >= 3.15: the emscripten files (config.site, the tool that embeds the
# trampoline module) moved from Tools/wasm to Platforms/emscripten
EMSCRIPTEN_DIR=Tools/wasm
if [ -d Platforms ]; then
  mv Platforms "${BUILD}/"
  EMSCRIPTEN_DIR=Platforms/emscripten
fi
# upstream only has the wasm32 file; what it turns off is not there on wasm64
# either (before, wasm64 was configured with an empty file)
CONFIG_SITE_FILE="./${EMSCRIPTEN_DIR}/config.site-wasm32-emscripten"

# Keep a copy of LICENSE for the recipe / package metadata
cp "${BUILD}/LICENSE" .


# ---------------------------------------------------------------------------
# Host-python symlinks expected by Emscripten tooling
# ---------------------------------------------------------------------------
# The Python build overwrites PYTHON=python.js; emcc/emar still need a real
# host interpreter under the versioned name.
ln -sf "${BUILD_PREFIX}/bin/python${PY_VERSION}" "${BUILD_PREFIX}/bin/python.js"
ln -sf "${BUILD_PREFIX}/bin/python${PY_VERSION}" "${BUILD_PREFIX}/bin/python.mjs"

# Recipe-provided files (patches are already applied by the recipe)
cp "${RECIPE_DIR}/Setup.local" .
cp "${RECIPE_DIR}/adjust_sysconfig.py" .

# ---------------------------------------------------------------------------
# Side modules: optional extension modules that are not part of the slim core
# (libpythonX.Y.a) but emscripten side modules in lib/pythonX.Y/lib-dynload,
# each one statically containing the C library it needs. The embedder of
# libpython (a MAIN_MODULE) then does not have to link openssl / sqlite / ...
# and `import ssl` works once the package with the side module is installed.
# The recipe outputs (python-ssl, python-sqlite3, ...) pick them by file name.
# ---------------------------------------------------------------------------
SIDE_MODULES_SSL="_ssl"
SIDE_MODULES_SQLITE3="_sqlite3"
SIDE_MODULES_LZMA="_lzma"
SIDE_MODULES_CJKCODECS="_multibytecodec _codecs_cn _codecs_hk _codecs_iso2022 _codecs_jp _codecs_kr _codecs_tw"
SIDE_MODULES_TEST="xxsubtype _xxtestfuzz _testbuffer _testinternalcapi _testcapi _testlimitedcapi _testclinic _testclinic_limited"
SIDE_MODULES="${SIDE_MODULES_SSL} ${SIDE_MODULES_SQLITE3} ${SIDE_MODULES_LZMA} ${SIDE_MODULES_CJKCODECS} ${SIDE_MODULES_TEST}"
# lib-dynload: CPython's standard directory for the stdlib's extension
# modules built as shared libraries (on Linux e.g. _ssl.cpython-314-x86_64-
# linux-gnu.so lives there). It is on sys.path by default, so `import _ssl`
# finds the side module there and python dlopens it; nothing to configure.
DYNLOAD_DIR="${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}/lib-dynload"

# Extra compiler flags a side module needs besides its MODULE_<NAME>_CFLAGS.
side_module_extra_cflags() {
  case "$1" in
    # _ssl.c has `#ifndef OPENSSL_THREADS / #error "Python requires
    # thread-safe OpenSSL"` (libopenssl-static is built without threads,
    # there are none in the browser). The define only silences that check:
    # it compiles no thread code and links no thread library. The locks
    # _ssl.c takes are CPython's own (PyMutex, PyThread_allocate_lock: no-ops
    # without threads) and openssl's (X509_STORE_lock: no-ops in a no-threads
    # openssl). generic-testing checks the side module has no thread code.
    _ssl) echo "-DOPENSSL_THREADS" ;;
  esac
}

# Append a *shared* section with the rules of the side modules to Setup.local.
# A "rule" is a line of CPython's Setup file format: how to build one
# extension module, `<module> <source files> <compiler / linker flags>`, e.g.
#   _lzma _lzmamodule.c
# (makesetup adds the configure flags MODULE__LZMA_CFLAGS / _LDFLAGS to a
# rule without flags). CPython's makesetup script turns each line into Makefile targets that
# compile and link that module; modules below `*shared*` become shared
# libraries (here: emscripten side modules) instead of builtins of
# libpython. The rules are taken from upstream's Modules/Setup.stdlib.in, so
# sources and flags follow CPython.
append_side_module_rules() {
  local setup_local="$1" mod rule extra upper
  echo '*shared*' >> "${setup_local}"
  for mod in ${SIDE_MODULES}; do
    rule="$(sed -n "s/^@MODULE_[A-Z0-9_]*_TRUE@\(${mod} .*\)\$/\1/p" "${BUILD}/Modules/Setup.stdlib.in")"
    if [[ -z "${rule}" ]]; then
      echo "no rule for side module ${mod} in Modules/Setup.stdlib.in"
      exit 1
    fi
    # makesetup only adds the configure flags to rules without any flag
    extra="$(side_module_extra_cflags "${mod}")"
    if [[ -n "${extra}" ]]; then
      upper="$(echo "${mod}" | tr '[:lower:]' '[:upper:]')"
      rule="${rule} \$(MODULE_${upper}_CFLAGS) ${extra} \$(MODULE_${upper}_LDFLAGS)"
    fi
    echo "${rule}" >> "${setup_local}"
  done
}

# Build one side module with CPython's own Makefile rule and install it.
# SIDE_MODULE=2 + the single exported init function: the linker only keeps
# what the module needs from the static C library (e.g. of libcrypto).
# The static C libraries must be built with -fvisibility=hidden (openssl, xz,
# sqlite >= build 5 are): a default-visibility function whose address is
# taken is exported by a side module (e.g. all of sqlite via its extension
# API table), and the dynamic linker may then bind it to another loaded copy.
build_side_module() {
  local mod="$1"
  local target="Modules/${mod}${EXT_SUFFIX}"
  (
    cd "${BUILD}"
    env -u INSTALL PREFIX="${PREFIX}" emmake make \
      PYTHON_FOR_BUILD="${HOSTPYTHON}" \
      CROSS_COMPILE=yes \
      BLDSHARED="\$(CC) -sSIDE_MODULE=2 -sEXPORTED_FUNCTIONS=_PyInit_${mod} -sWASM_BIGINT" \
      "${target}" \
      -j"${CPU_COUNT}"
    cp "${target}" "${DYNLOAD_DIR}/"
  )
}

# ---------------------------------------------------------------------------
# Configure
# ---------------------------------------------------------------------------
cp Setup.local "${BUILD}/Modules/"
append_side_module_rules "${BUILD}/Modules/Setup.local"

(
  cd "${BUILD}"

  # Site overrides for the wasm${WASM_BITNESS}-emscripten config
  echo 'ac_cv_lib_uuid_uuid_generate_time_safe=no' >> "${CONFIG_SITE_FILE}"
  echo 'have_uuid=no' >> "${CONFIG_SITE_FILE}"

  ac_cv_header_fcntl_h=yes \
  ac_cv_func_fcntl=yes \
  ac_cv_func_mbstowcs=yes \
  ac_cv_broken_mbstowcs=yes \
  ac_cv_file__dev_ptmx=no \
  ac_cv_file__dev_ptc=no \
  ac_cv_func_memfd_create=no \
  LIBSQLITE3_CFLAGS="-I${PREFIX}/include" \
  LIBSQLITE3_LIBS="-L${PREFIX}/lib -lsqlite3" \
  ZLIB_CFLAGS="-I${PREFIX}/include" \
  ZLIB_LIBS="-L${PREFIX}/lib -lz" \
  BZIP2_CFLAGS="-I${PREFIX}/include" \
  BZIP2_LIBS="-L${PREFIX}/lib -lbz2" \
  LIBMPDEC_CFLAGS="-I${PREFIX}/include" \
  LIBMPDEC_LIBS="-L${PREFIX}/lib -lmpdec" \
  LIBEXPAT_CFLAGS="-I${PREFIX}/include" \
  LIBEXPAT_LDFLAGS="-L${PREFIX}/lib -lexpat" \
  CONFIG_SITE="${CONFIG_SITE_FILE}" \
  READELF=true \
  LLVM_AR="$(command -v emar)" \
  emconfigure ./configure \
    CFLAGS="${PYTHON_CFLAGS} -I${PREFIX}/include" \
    CPPFLAGS="-I${PREFIX}" \
    LDFLAGS="-L${PREFIX}/lib" \
    PLATFORM_TRIPLET="${PLATFORM_TRIPLET}" \
    --without-pymalloc \
    --disable-shared \
    --disable-ipv6 \
    --enable-big-digits=30 \
    --with-system-libmpdec \
    --with-system-expat \
    ${LTO_ARGS} \
    ${THREAD_ARGS} \
    --host=wasm${WASM_BITNESS}-unknown-emscripten \
    --build="$(./config.guess)" \
    --prefix="${PREFIX}" \
    --with-build-python="${BUILD_PREFIX}/bin/python"

)

# ---------------------------------------------------------------------------
# Patch generated Makefile (libinstall deps, extra objects, SIMD again)
# ---------------------------------------------------------------------------
(
  cd "${BUILD}"

  # Clear out libinstall deps (we install what we need explicitly)
  sed -i -e 's/libinstall:.*/libinstall:/' Makefile

  # wasm-gc call trampoline (Python/emscripten_trampoline_inner.c, loaded at
  # runtime by Python/emscripten_trampoline.c): upstream only targets wasm32.
  # On wasm64 use emscripten_trampoline_inner_wasm64.c (see there and the
  # comment in recipe.yaml), same clang invocation with the wasm64 target.
  if [[ "${WASM_BITNESS}" == "64" ]]; then
    cp "${RECIPE_DIR}/emscripten_trampoline_inner_wasm64.c" Python/
    sed -i -e 's|^\(\t.*/clang -o \$@ \)\$<\( -mgc .*\)-target wasm32-unknown-unknown|\1$(srcdir)/Python/emscripten_trampoline_inner_wasm64.c\2-target wasm64-unknown-unknown|' Makefile
    grep -q -- "emscripten_trampoline_inner_wasm64.c .*-target wasm64-unknown-unknown" Makefile
  fi

  # With threads the memory is shared, and a module that imports it must say
  # so, or it does not link ("mismatch in shared state of memory") and Python
  # falls back to the JS trampoline, which breaks JSPI.
  # (a shared memory has a maximum size, and the one the module names must not
  # be smaller than the real one: the largest emscripten allows, 4 or 16 GB)
  if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    if [[ "${WASM_BITNESS}" == "64" ]]; then MAX_MEMORY=17179869184; else MAX_MEMORY=4294967296; fi
    sed -i -e 's|^\(\t.*/clang -o \$@ .* -mgc \)|\1-matomics -mbulk-memory -Wl,--shared-memory -Wl,--max-memory='${MAX_MEMORY}' |' Makefile
    grep -q -- "-mgc -matomics -mbulk-memory -Wl,--shared-memory" Makefile
  fi
)

# ---------------------------------------------------------------------------
# Build static libpython
# ---------------------------------------------------------------------------
(
  cd "${BUILD}"
  sed -i \
    -e 's/^LIBHACL_BLAKE2_SIMD128_OBJS=.*/LIBHACL_BLAKE2_SIMD128_OBJS=/' \
    -e 's/^LIBHACL_BLAKE2_SIMD256_OBJS=.*/LIBHACL_BLAKE2_SIMD256_OBJS=/' \
    Makefile

  make regen-frozen
  env -u INSTALL PREFIX="${PREFIX}" emmake make \
    PYTHON_FOR_BUILD="${HOSTPYTHON}" \
    CROSS_COMPILE=yes \
    "${LIB}" \
    -j"${CPU_COUNT}"
)

# ---------------------------------------------------------------------------
# Build the side modules (lib/pythonX.Y/lib-dynload/*.so)
# ---------------------------------------------------------------------------
EXT_SUFFIX="$(sed -n 's/^EXT_SUFFIX=[[:space:]]*//p' "${BUILD}/Makefile")"
mkdir -p "${DYNLOAD_DIR}"
for mod in ${SIDE_MODULES}; do
  build_side_module "${mod}"
done

# ---------------------------------------------------------------------------
# First sysconfigdata generation (matches former "sysconfigdata" make target)
# ---------------------------------------------------------------------------
(
  cd "${BUILD}"
  _PYTHON_SYSCONFIGDATA_NAME="${SYSCONFIG_NAME}" \
  _PYTHON_PROJECT_BASE="${BUILD}" \
  "${HOSTPYTHON}" -m sysconfig --generate-posix-vars
)
PYBUILDDIR="${BUILD}/$(cat "${BUILD}/pybuilddir.txt")"
ROOT="${ROOT}" PYTHONPATH="${PYBUILDDIR}" python"${PYMAJOR}.${PYMINOR}" adjust_sysconfig.py
mkdir -p "${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}"
cp "${PYBUILDDIR}/${SYSCONFIG_NAME}.py" "${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}/"
cp "${PYBUILDDIR}/${SYSCONFIG_NAME}.py" "${SYSCONFIGDATA_DIR}/"

# ---------------------------------------------------------------------------
# Install headers + lib (inclinstall / libinstall)
# ---------------------------------------------------------------------------
(
  cd "${BUILD}"

  sed -i \
    -e 's/^LIBHACL_BLAKE2_SIMD128_OBJS=.*/LIBHACL_BLAKE2_SIMD128_OBJS=/' \
    -e 's/^LIBHACL_BLAKE2_SIMD256_OBJS=.*/LIBHACL_BLAKE2_SIMD256_OBJS=/' \
    Makefile

  sysconfigpath="$(pwd)/$(cat pybuilddir.txt)/${SYSCONFIG_NAME}.py"
  touch "${LIB}"

  # Python >= 3.15: libinstall installs _missing_stdlib_info.py, the messages
  # the traceback module prints when a stdlib module cannot be imported.
  # Upstream writes it in `make checksharedmods`, which needs a python that
  # runs on the build machine. missing_stdlib.json adds our messages: which
  # package has the module (python-ssl, ...).
  if grep -q -- --generate-missing-stdlib-info Makefile; then
    _PYTHON_SYSCONFIGDATA_NAME="${SYSCONFIG_NAME}" \
    PYTHONPATH="$(dirname "${sysconfigpath}")" \
    "${HOSTPYTHON}" Tools/build/check_extension_modules.py --cross-compiling \
      --generate-missing-stdlib-info \
      --with-missing-stdlib-config="${RECIPE_DIR}/missing_stdlib.json"
  fi

  # Python 3.14+ libinstall expects build-details.json (PEP 739). The wasm
  # cross-build path does not produce it automatically; generate it first
  # (same fix as upstream pyodide cpython/Makefile).
  env -u INSTALL PREFIX="${PREFIX}" \
    _PYTHON_SYSCONFIGDATA_NAME="${SYSCONFIG_NAME}" \
    PYTHON_SYSCONFIGDATA_PATH="${sysconfigpath}" \
    PYTHON_FOR_BUILD="${HOSTPYTHON}" \
    emmake make build-details.json

  # Explicitly clear INSTALL so it cannot override Python's install program.
  # Pass PREFIX= for any recipes that consult the environment.
  env -u INSTALL \
  PREFIX="${PREFIX}" \
  _PYTHON_SYSCONFIGDATA_NAME="${SYSCONFIG_NAME}" \
  PYTHON_SYSCONFIGDATA_PATH="${sysconfigpath}" \
  emmake make \
    PYTHON_FOR_BUILD="${HOSTPYTHON}" \
    CROSS_COMPILE=yes \
    inclinstall libinstall "${LIB}" \
    -j"${CPU_COUNT}"

  cp "${LIB}" "${PREFIX}/lib/"

  # pkg-config files are installed by libainstall upstream; we only want those
  # files (not python-config / idle / pydoc / config leftovers from that target).
  mkdir -p "${PREFIX}/lib/pkgconfig"
  PC_SUFFIX="${PYMAJOR}.${PYMINOR}${CPYTHON_ABI_FLAGS}"
  cp Misc/python.pc "${PREFIX}/lib/pkgconfig/python-${PC_SUFFIX}.pc"
  cp Misc/python-embed.pc "${PREFIX}/lib/pkgconfig/python-${PC_SUFFIX}-embed.pc"
  ln -sf "python-${PC_SUFFIX}.pc" "${PREFIX}/lib/pkgconfig/python3.pc"
  ln -sf "python-${PC_SUFFIX}-embed.pc" "${PREFIX}/lib/pkgconfig/python3-embed.pc"
)

# ---------------------------------------------------------------------------
# Final sysconfigdata generation + install (matches former install recipe tail)
# ---------------------------------------------------------------------------
_PYTHON_SYSCONFIGDATA_NAME="${SYSCONFIG_NAME}" \
_PYTHON_PROJECT_BASE="${BUILD}" \
"${HOSTPYTHON}" -m sysconfig --generate-posix-vars

# pybuilddir.txt is written relative to cwd by the host python invocation above
PYBUILDDIR="$(cat pybuilddir.txt)"
PYTHONPATH="${PYBUILDDIR}" python"${PYMAJOR}.${PYMINOR}" adjust_sysconfig.py

mkdir -p "${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}"
cp "${PYBUILDDIR}/${SYSCONFIG_NAME}.py" "${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}/"
mkdir -p "${SYSCONFIGDATA_DIR}"
cp "${PYBUILDDIR}/${SYSCONFIG_NAME}.py" "${SYSCONFIGDATA_DIR}/"

# Historical location used by the package
cp "${SYSCONFIGDATA_DIR}/${SYSCONFIG_NAME}.py" "${PREFIX}/etc/conda/"

rm -rf "${PYBUILDDIR}"
rm -f pybuilddir.txt
# Also clean the one left under BUILD if still present
rm -rf "${BUILD}/$(cat "${BUILD}/pybuilddir.txt" 2>/dev/null || true)" 2>/dev/null || true
rm -f "${BUILD}/pybuilddir.txt" 2>/dev/null || true

# ---------------------------------------------------------------------------
# Collect extra static libraries from extension modules.
# These are the HACL* hash libraries, the only bundled code left: libmpdec and
# expat are the packages mpdecimal-static and libexpat-static.
# ---------------------------------------------------------------------------
PY_STATIC_LIBDIR="${PREFIX}/lib/python${PYMAJOR}.${PYMINOR}/static"
mkdir -p "${PY_STATIC_LIBDIR}"

for module in "${BUILD}/Modules"/*; do
  [ -d "${module}" ] || continue
  cp "${module}"/*.a "${PY_STATIC_LIBDIR}/" 2>/dev/null || true
done

# ---------------------------------------------------------------------------
# Shared libpython (the output `libpython`): lib/libpythonX.Y.so, an emscripten
# side module with all of libpythonX.Y.a and what it needs of the static
# libraries an embedder would link (the list of build_tests.sh). A main module
# without Python (R: reticulate) loads it with dlopen and finds the C API with
# dlsym. libpython_shared.c: what only the shared library needs.
# The main module must be linked like R's: -sMAIN_MODULE=1, wasm exceptions
# and wasm longjmp, a stack of some MB, libc++.
# -mno-extended-const: on wasm64 emscripten turns extended-const on, wasm-ld
# then writes one data segment per section (offset: __memory_base + n), and
# Binaryen's post-emscripten pass does not find the EM_JS_DEPS data in them
# ("Segment data not found between symbols __start_em_lib_deps ..."). Without
# the feature there is one segment, as on wasm32, where the flag changes
# nothing.
# ---------------------------------------------------------------------------
emcc ${OPTFLAGS} -fPIC -c "${RECIPE_DIR}/libpython_shared.c" -o libpython_shared.o
emcc ${OPTFLAGS} \
  -sSIDE_MODULE=1 \
  -mno-extended-const \
  -fwasm-exceptions -sSUPPORT_LONGJMP \
  libpython_shared.o \
  -Wl,--whole-archive "${PREFIX}/lib/${LIB}" -Wl,--no-whole-archive \
  "${PREFIX}/lib/libexpat.a" \
  "${PREFIX}/lib/libmpdec.a" \
  "${PY_STATIC_LIBDIR}"/libHacl_Hash_*.a \
  "${PREFIX}/lib/libbz2.a" \
  "${PREFIX}/lib/libz.a" \
  "${PREFIX}/lib/libffi.a" \
  "${PREFIX}/lib/libzstd.a" \
  -o "${PREFIX}/lib/libpython${PYMAJOR}.${PYMINOR}${CPYTHON_ABI_FLAGS}.so"



# ---------------------------------------------------------------------------
# Stub commands (cross build; no native interpreter on the target)
# ---------------------------------------------------------------------------
cat > "${PREFIX}/bin/wheel" <<'EOF'
#!/bin/bash
echo "wheel is not supported on this platform."
exit 1
EOF
chmod +x "${PREFIX}/bin/wheel"

cat > "${PREFIX}/bin/pip" <<'EOF'
#!/bin/bash
echo "pip is not supported on this platform."
exit 1
EOF
chmod +x "${PREFIX}/bin/pip"

cat > "${PREFIX}/bin/python${PY_VERSION}" <<'EOF'
#!/bin/bash
echo "python3 is not supported on this platform."
exit 1
EOF
chmod +x "${PREFIX}/bin/python${PY_VERSION}"

ln -sf "python${PY_VERSION}" "${PREFIX}/bin/python"
ln -sf "python${PY_VERSION}" "${PREFIX}/bin/python3"

# ---------------------------------------------------------------------------
# Licenses
# ---------------------------------------------------------------------------
# those of the static libraries, for the outputs: they do not see the host
# environment of this script, only the work folder and the new files
cp -r "${PREFIX}/share/licenses" "${ROOT}/library-licenses"

mkdir -p "${PREFIX}/share/licenses/libpython-static"
cp "${BUILD}/LICENSE" "${BUILD}/Doc/license.rst" "${RECIPE_DIR}/HACL_LICENSE.txt" \
   "${PREFIX}/share/licenses/libpython-static/"

echo "Build finished successfully."