#!/usr/bin/env bash
set -euxo pipefail

# The Makefiles call the `ar` of the build machine, which writes no symbol
# index for wasm objects (on macOS the library came out empty).
mkdir -p "${SRC_DIR}/bin-emar"
printf '#!/bin/sh\nexec emar "$@"\n' > "${SRC_DIR}/bin-emar/ar"
chmod +x "${SRC_DIR}/bin-emar/ar"
export PATH="${SRC_DIR}/bin-emar:${PATH}"

# For patches/0001: what the static libraries need, and the options for
# linking the interpreter
export GSL_LDLIBS="-lgsl-symlink -L${PREFIX}/lib -lgslcblas"
export NORMALIZ_LDLIBS="-L${PREFIX}/lib -leanticxx -leantic -lnauty -lflint -lmpfr -lgmpxx -lgmp"
export COCOA5_LDLIBS="-sINITIAL_MEMORY=128MB -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sSTACK_SIZE=32MB -sFORCE_FILESYSTEM=1 -sEXIT_RUNTIME=1 -sEXPORTED_RUNTIME_METHODS=FS,ENV,TTY"

# Boost.Asio (for the socket functions) has to be told that there are none
if [[ -z "${EM_FORGE_THREADS:-}" ]]; then
  CXXFLAGS="${CXXFLAGS:-} -DBOOST_ASIO_DISABLE_THREADS"
fi

# -isystem, so that the headers of the source come first: normaliz-static
# brings cocoalib-static, whose headers say that there is no Normaliz, Frobby,
# gfan and GSL.
# -include iterator: as in the cocoalib recipe
emconfigure ./configure \
    --with-cxx=em++ \
    --with-cxxflags="${CXXFLAGS:-} -fPIC -include iterator -isystem ${PREFIX}/include" \
    --with-libgmp="${PREFIX}/lib/libgmp.a" \
    --with-libcddgmp="${PREFIX}/lib/libcddgmp.a" \
    --with-boost-hdr-dir="${PREFIX}/include" \
    --with-libfrobby="${PREFIX}/lib/libfrobby.a" \
    --with-libgfan="${PREFIX}/lib/libgfan.a" \
    --with-libgsl="${PREFIX}/lib/libgsl.a" \
    --with-libnormaliz="${PREFIX}/lib/libnormaliz.a" \
    --with-libntl="${PREFIX}/lib/libntl.a" \
    --disable-mempool \
    --no-qt-gui \
    --no-readline \
    --prefix="${PREFIX}"

emmake make -j"${CPU_COUNT}" library
emmake make -j"${CPU_COUNT}" cocoa5 RUN=node

# No `make install`: it only installs libcocoa.a and the headers, which are
# the package cocoalib-static.
mkdir -p "${PREFIX}/bin/cocoa5"
cp src/CoCoA-5/CoCoAInterpreter "${PREFIX}/bin/cocoa5/CoCoAInterpreter.js"
cp src/CoCoA-5/CoCoAInterpreter.wasm "${PREFIX}/bin/cocoa5/"

EMSCRIPTEN_DIR="$(dirname "$(readlink -f "$(command -v emcc)")")"
python3 "${EMSCRIPTEN_DIR}/tools/file_packager.py" \
    "${PREFIX}/bin/cocoa5/CoCoAInterpreter.data" \
    --preload "${SRC_DIR}/src/CoCoA-5/packages@/src/CoCoA-5/packages" \
    --preload "${SRC_DIR}/src/CoCoA-5/tests@/src/CoCoA-5/tests" \
    --preload "${SRC_DIR}/src/CoCoA-5/CoCoAManual@/src/CoCoA-5/CoCoAManual" \
    --js-output="${PREFIX}/bin/cocoa5/CoCoAInterpreter.data.js"

cp -r web/* "${PREFIX}/bin/cocoa5/"
