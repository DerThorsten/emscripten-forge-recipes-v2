#!/bin/bash
set -e

# header-only: only installs the header and the cmake files
emcmake cmake ${CMAKE_ARGS} -S . -B build \
  -GNinja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=$PREFIX \
  -DFXDIV_BUILD_TESTS=OFF \
  -DFXDIV_BUILD_BENCHMARKS=OFF

ninja -C build install

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
