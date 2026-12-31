#!/bin/bash
set -e

# Headers only. The declarations of BLAS and LAPACK return void, as the
# functions of our openblas do; do not change them.
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_LIBDIR=lib

emmake make -C build install

# the license, for the packages these headers are compiled into
mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
