#!/bin/bash

set -xeuo pipefail

mkdir build
cd build

# the thread pool only in the threaded flavor (compiler emscripten-mt)
THREADING=OFF
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    THREADING=ON
fi

cmake \
    ${CMAKE_ARGS} \
    -DBUILD_SHARED_LIBS=OFF \
    -DOPENEXR_LIB_SUFFIX="" \
    -DOPENEXR_ENABLE_THREADING=$THREADING \
    -DOPENEXR_ENABLE_SIMD=OFF \
    -DOPENEXR_BUILD_TOOLS=OFF \
    -DOPENEXR_BUILD_EXAMPLES=OFF \
    -DBUILD_TESTING=OFF \
    ..

make -j2
make install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE.md $PREFIX/share/licenses/$PKG_NAME/
