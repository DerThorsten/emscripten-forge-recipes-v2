#!/bin/bash
set -euxo pipefail

emcmake cmake ${CMAKE_ARGS} -S "${SRC_DIR}" -B build -G Ninja \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DARGPARSE_BUILD_TESTS=OFF \
    -DCMAKE_BUILD_TYPE=Release

ninja -C build install

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
