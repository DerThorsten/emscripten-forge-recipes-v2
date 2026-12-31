#!/bin/bash
set -ex

# the bundled amplmp headers call exit() and use errno without <cstdlib> /
# <cerrno>; the libc++ of emscripten 7 no longer brings them in
export CXXFLAGS="${CXXFLAGS} -include cstdlib -include cerrno"

mkdir build
cd build

# Configure step
emcmake cmake ${CMAKE_ARGS} ..                  \
    -GNinja                                     \
    -DCMAKE_PREFIX_PATH:PATH=${PREFIX}          \
    -DCMAKE_INSTALL_PREFIX:PATH=${PREFIX}       \
    -DCMAKE_INSTALL_LIBDIR=lib                  \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON        \
    -DCMAKE_BUILD_TYPE=Release                  \
    -DSHARED=OFF                                \
    -DREADLINE=OFF                              \
    -DTPI=none                                  \
    -DBUILD_TESTING=OFF                         \
    -DZLIB_LIBRARY="${PREFIX}/lib/libz.a"       \
    -DZLIB_INCLUDE_DIR="${PREFIX}/include"      \
    -DSTATIC_GMP=ON                             \
    -DGMP_DIR="${PREFIX}"                       \
    -DGMP_INCLUDE_DIRS="${PREFIX}/include"      \
    -DGMP_LIBRARY="${PREFIX}/lib/libgmp.a"      \
    -DMPFR_DIR="${PREFIX}"                      \
    -DMPFR_INCLUDE_DIRS="${PREFIX}/include"     \
    -DMPFR_LIBRARY="${PREFIX}/lib/libmpfr.a"    \
    -DBoost_DIR="${RECIPE_DIR}/boost-cmake"     \
    -DEXACTSOLVE=ON                             \
    -DPAPILO=OFF                                \
    -DZIMPL=OFF                                 \
    -DIPOPT=OFF

ninja install

# Copy wasm files also
cp bin/*.wasm $PREFIX/bin/

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
