#!/bin/bash
set -eux

mkdir build
cd build

cmake ${CMAKE_ARGS} .. \
    -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_PREFIX_PATH=$PREFIX \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=BOTH \
    -Dpybind11_DIR=$BUILD_PREFIX/share/cmake/pybind11 \
    -DPYBIND11_FINDPYTHON=ON \
    -DPython_EXECUTABLE=$BUILD_PREFIX/bin/python \
    -DPython_INCLUDE_DIR=$BUILD_PREFIX/include/python3.14

ninja install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
