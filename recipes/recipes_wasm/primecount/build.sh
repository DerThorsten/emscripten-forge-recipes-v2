#!/usr/bin/env bash
set -euxo pipefail

# primecount 9.1 always has its thread pool. Without threads: one that calls
# everything in the calling thread, so that nothing refers to pthread_create.
if [ -z "${EM_FORGE_THREADS:-}" ]; then
    cp "${RECIPE_DIR}/ThreadPool.cpp" src/threadpool/ThreadPool.cpp
fi

# link against primesieve-static instead of the bundled copy
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DCMAKE_PREFIX_PATH="${PREFIX}" \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DBUILD_LIBPRIMESIEVE=OFF \
    -DBUILD_SHARED_LIBS=OFF \
    -DBUILD_STATIC_LIBS=ON \
    -DBUILD_TESTS=OFF

emmake make -C build -j${CPU_COUNT}
emmake make -C build install

# cmake only installs primecount.js
cp build/primecount.wasm "${PREFIX}/bin/"

mkdir -p $PREFIX/share/licenses/primecount-static
cp $SRC_DIR/COPYING $PREFIX/share/licenses/primecount-static/
