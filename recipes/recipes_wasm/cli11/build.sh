#!/bin/bash
set -e

# header-only: only installs headers and cmake / pkg-config files
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -GNinja \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCLI11_BUILD_TESTS=OFF \
    -DCLI11_BUILD_EXAMPLES=OFF \
    -DCLI11_BUILD_DOCS=OFF \
    -DCMAKE_INSTALL_LIBDIR=lib

ninja -C build install
