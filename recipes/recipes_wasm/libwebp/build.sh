#!/bin/bash
set -ex

# thread support only in the threaded flavor (compiler emscripten-mt)
USE_THREAD=OFF
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    USE_THREAD=ON
fi

mkdir bld
cd bld

emcmake cmake ${CMAKE_ARGS} .. -GNinja \
  -DCMAKE_INSTALL_PREFIX=${PREFIX} \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DBUILD_SHARED_LIBS=OFF \
  -DWEBP_BUILD_ANIM_UTILS=OFF \
  -DWEBP_BUILD_CWEBP=OFF \
  -DWEBP_BUILD_DWEBP=OFF \
  -DWEBP_BUILD_VWEBP=OFF \
  -DWEBP_BUILD_GIF2WEBP=OFF \
  -DWEBP_BUILD_IMG2WEBP=OFF \
  -DWEBP_BUILD_WEBPINFO=OFF \
  -DWEBP_BUILD_WEBPMUX=OFF \
  -DWEBP_BUILD_EXTRAS=OFF \
  -DWEBP_USE_THREAD=$USE_THREAD

ninja
ninja install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
