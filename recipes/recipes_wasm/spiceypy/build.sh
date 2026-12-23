#!/usr/bin/env bash
set -ex

# Setup toolchain
emscripten_root=$(em-config EMSCRIPTEN_ROOT)
toolchain_path="${emscripten_root}/cmake/Modules/Platform/Emscripten.cmake"

# CSPICE (via cspice-cmake-spiceypy) is fetched and built in-tree by
# SpiceyPy's CMakeLists.txt and vendored into site-packages/spiceypy.libs/
export CMAKE_BUILD_PARALLEL_LEVEL="${CPU_COUNT}"
export CMAKE_ARGS="${CMAKE_ARGS} -DCMAKE_TOOLCHAIN_FILE=${toolchain_path}"

# For emscripten that CMakeLists.txt downloads the 32 bit toolkit, where
# SpiceInt and f2c's integer are `long`: 64 bit on wasm64, while spiceypy
# passes c_int ("Cannot convert 10 to a BigInt" on the first ctypes call).
# The 64 bit toolkit declares them as `int`.
if [ "${target_platform}" = "emscripten-wasm64" ]; then
    gzip -dc cspice64.tar.Z | tar -xf -
    export CSPICE_SRC="${SRC_DIR}/cspice"
fi

# scikit-build-core gives cmake 5 seconds to answer; its first start can take longer
cmake --version

${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation -Cinstall.strip=false
