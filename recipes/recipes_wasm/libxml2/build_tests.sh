#!/bin/bash
set -e

# Standalone-executable flags (not a SIDE_MODULE, since we invoke via node).
export CFLAGS="${CFLAGS} ${EM_FORGE_CFLAGS_BASE} -I${PREFIX}/include"
export LDFLAGS="${LDFLAGS} ${EM_FORGE_LDFLAGS_BASE}"

# (CMAKE_C_FLAGS on the command line: emscripten's toolchain file takes the
# pointer size from it, wasm64 has -m64 there; it does not see $CFLAGS)
emcmake cmake -S tests -B build_tests \
    -GNinja \
    -DCMAKE_C_FLAGS="${CFLAGS}" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_PREFIX_PATH="${PREFIX}" \
    -Dlibxml2_DIR="${PREFIX}/lib/cmake/libxml2" \
    -DZLIB_DIR="${PREFIX}/lib/cmake/zlib"

emmake ninja -C build_tests

# When linking against the shared libxml2, node needs to locate both it and
# its NEEDED dylibs (libz.so) beside the test binary.
if [ -f "${PREFIX}/lib/libxml2.so" ]; then
    cp "${PREFIX}/lib/libxml2.so" build_tests/
fi
if [ -f "${PREFIX}/lib/libz.so" ]; then
    cp "${PREFIX}/lib/libz.so" build_tests/
fi

echo "Running libxml2 link tests..."
node build_tests/test_libxml2.js
