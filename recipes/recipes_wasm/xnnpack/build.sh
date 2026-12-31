#!/bin/bash
set -exuo pipefail

export CFLAGS="${CFLAGS:-} ${EM_FORGE_SIDE_MODULE_CFLAGS:-}"
export CXXFLAGS="${CXXFLAGS:-} ${EM_FORGE_SIDE_MODULE_CFLAGS:-}"
export LDFLAGS="${LDFLAGS:-} ${EM_FORGE_SIDE_MODULE_LDFLAGS:-}"

# Upstream always takes pthreadpool's single-threaded version on emscripten
PTHREADPOOL_THREADS=OFF
if [[ -n "${EM_FORGE_THREADS:-}" ]]; then
    PTHREADPOOL_THREADS=ON
fi

# cpuinfo and FXdiv come from our packages (system_deps.cmake); the
# *_SOURCE_DIR of each dependency is set so that nothing is downloaded.
# WASMRELAXEDSIMDFP16: half precision instructions are not enabled in browsers
# and node, and a module that contains one does not load at all.
emcmake cmake -GNinja -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DCMAKE_PREFIX_PATH="${PREFIX}" \
    -DCMAKE_PROJECT_INCLUDE="${RECIPE_DIR}/system_deps.cmake" \
    -DCPUINFO_SOURCE_DIR="${PREFIX}" \
    -DFXDIV_SOURCE_DIR="${PREFIX}" \
    -DPTHREADPOOL_SOURCE_DIR="${SRC_DIR}/pthreadpool" \
    -DPTHREADPOOL_EMSCRIPTEN_THREADS="${PTHREADPOOL_THREADS}" \
    -DXNNPACK_LIBRARY_TYPE=static \
    -DXNNPACK_BUILD_TESTS=OFF \
    -DXNNPACK_BUILD_BENCHMARKS=OFF \
    -DXNNPACK_BUILD_ALL_MICROKERNELS=OFF \
    -DXNNPACK_USE_SYSTEM_LIBS=OFF \
    -DXNNPACK_ENABLE_ASSEMBLY=OFF \
    -DXNNPACK_ENABLE_KLEIDIAI=OFF \
    -DXNNPACK_ENABLE_WASMRELAXEDSIMDFP16=OFF

ninja -C build install

# XNNPACK does not install a CMake config file: ours, for
# find_package(XNNPACK CONFIG)
mkdir -p "${PREFIX}/lib/cmake/xnnpack"
cp "${RECIPE_DIR}/XNNPACKConfig.cmake" "${PREFIX}/lib/cmake/xnnpack/"

# the licenses, for the packages these libraries are linked into
mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
cp "${SRC_DIR}/pthreadpool/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/LICENSE-pthreadpool"
