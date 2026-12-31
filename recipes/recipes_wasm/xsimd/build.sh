#!/bin/bash
set -e

# header-only: only installs headers and cmake files
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DBUILD_TESTS=OFF

ninja -C build install

# the license, for the packages these headers are compiled into
mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
