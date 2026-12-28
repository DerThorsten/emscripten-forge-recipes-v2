#!/bin/bash
set -ex

emcmake cmake -GNinja -S tests -B build_tests \
  -DCMAKE_BUILD_TYPE=Release \
  -DXNNPACK_DIR="${PREFIX}/lib/cmake/xnnpack"
ninja -C build_tests
node build_tests/test_xnnpack.js
