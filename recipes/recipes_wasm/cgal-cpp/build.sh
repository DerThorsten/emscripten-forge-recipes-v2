#!/usr/bin/env bash
set -euo pipefail

# CGAL is header-only since 5.0. The build simply installs headers plus the
# CMake package config (CGALConfig.cmake) so downstream find_package(CGAL) works.

mkdir -p build
cd build

emcmake cmake ${CMAKE_ARGS} .. \
    -GNinja \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DCMAKE_PREFIX_PATH="${PREFIX}" \
    -DCMAKE_BUILD_TYPE=Release \
    -DWITH_examples=OFF \
    -DWITH_demos=OFF \
    -DWITH_tests=OFF

ninja install

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${SRC_DIR}/LICENSE.LGPL" "${SRC_DIR}/LICENSE.GPL" "${PREFIX}/share/licenses/${PKG_NAME}/"
