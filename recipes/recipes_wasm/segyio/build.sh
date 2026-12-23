#!/bin/bash
set -euxo pipefail

mkdir build
cd build

# BUILD_TESTING=OFF: the bundled catch2 does not compile with the libc++ of
# emscripten 7 (std::nothrow without <new>), and the tests are not run anyway.
emcmake cmake ${CMAKE_ARGS} .. \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON \
    -DHAVE_FSTATI64=0 \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
    -DBUILD_TESTING=OFF \
    -DBUILD_PYTHON=OFF \
    -DBUILD_BIN=OFF


emmake make
emmake make install


cd ../python
${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation
