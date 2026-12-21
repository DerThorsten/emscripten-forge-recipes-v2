#!/bin/bash
set -e

# header-only: only installs the header and the cmake files
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DEXPECTED_BUILD_TESTS=OFF

ninja -C build install
