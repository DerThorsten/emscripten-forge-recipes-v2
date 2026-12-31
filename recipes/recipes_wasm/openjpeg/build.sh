#!/bin/bash
set -ex

# thread support only in the threaded flavor (compiler emscripten-mt)
USE_THREAD=OFF
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    USE_THREAD=ON
fi

mkdir build
cd build

emcmake cmake ${CMAKE_ARGS} $SRC_DIR -GNinja \
      -DCMAKE_INSTALL_PREFIX=$PREFIX \
      -DCMAKE_PREFIX_PATH=$PREFIX \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
      -DBUILD_SHARED_LIBS=OFF \
      -DBUILD_STATIC_LIBS=ON \
      -DOPJ_USE_THREAD=$USE_THREAD \
      -DBUILD_JPWL=OFF \
      -DBUILD_CODEC=OFF

ninja
ninja install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
