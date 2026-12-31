#!/bin/bash
set -euo pipefail

export CFLAGS="${CFLAGS:-} ${EMCC_CFLAGS:-} -Wno-pass-failed"
# -include vector: mlas/lib/qlutgemm.cpp uses std::vector without <vector>
export CXXFLAGS="${CXXFLAGS:-} ${EMCC_CFLAGS:-} -Wno-pass-failed -include vector"

# ORT downloads Dawn (for the WebGPU provider) while configuring and applies
# its own patches from cmake/patches/dawn. Ours is added to the last of them.
cat "${RECIPE_DIR}/patches/dawn-emscripten-forge.patch" >> cmake/patches/dawn/dawn_parallel_build_fix.patch

# The threads flavor is onnxruntime's own threads build. (The flavor's
# -pthread alone already makes sessions use the thread pools of the env, see
# session_options.h; without this option MLAS would not use them.)
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    ORT_THREADS=ON
else
    ORT_THREADS=OFF
fi

# ORT cmake entry point is in the cmake/ subdirectory.
# --compile-no-warning-as-error: ORT sets COMPILE_WARNING_AS_ERROR on its
# targets, and clang 23 / emscripten 6 add new warnings (deprecations in the
# vendored abseil, nodiscard, unused templates, ...)
emcmake cmake --compile-no-warning-as-error -S cmake -B build \
    -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -Donnxruntime_BUILD_WEBASSEMBLY=ON \
    -Donnxruntime_BUILD_WEBASSEMBLY_STATIC_LIB=ON \
    -Donnxruntime_ENABLE_WEBASSEMBLY_SIMD=ON \
    -Donnxruntime_ENABLE_WEBASSEMBLY_THREADS=${ORT_THREADS} \
    -Donnxruntime_USE_WEBGPU=ON \
    -Donnxruntime_USE_WEBNN=OFF \
    -Donnxruntime_DISABLE_WASM_EXCEPTION_CATCHING=ON \
    -Donnxruntime_ENABLE_RTTI=OFF \
    -Donnxruntime_BUILD_UNIT_TESTS=OFF \
    -Donnxruntime_BUILD_BENCHMARKS=OFF \
    -Donnxruntime_USE_FULL_PROTOBUF=OFF \
    -Donnxruntime_WGSL_TEMPLATE=static \
    -DCMAKE_INSTALL_PREFIX=${PREFIX} \
    -DFETCHCONTENT_QUIET=OFF

# -k 0: a failed build shows every error, not only the first
emmake ninja -C build -j"${CPU_COUNT}" -k 0

# cd build
# ninja install

#Install static library
mkdir -p "${PREFIX}/lib"
cp build/libonnxruntime_webassembly.a "${PREFIX}/lib/"

echo "✅ onnxruntime-wasm build complete ✅"

# Install C/C++ API headers per the ORT wasm static lib documentation:
# https://onnxruntime.ai/docs/build/web.html
mkdir -p "${PREFIX}/include/onnxruntime"

#copy all public headers
cp -r include/onnxruntime/. "${PREFIX}/include/onnxruntime/"

echo "✅ onnxruntime-wasm headers installed ✅"

# Install the vendored emdawnwebgpu package used by the WebGPU provider so
# downstream consumers can link the same runtime glue expected by ORT.
EMDAWN_SRC_ROOT="build/_deps/dawn-src"
EMDAWN_GEN_ROOT="build/_deps/dawn-build/gen/src/emdawnwebgpu"
EMDAWN_PREFIX="${PREFIX}/share/emdawnwebgpu"

mkdir -p "${EMDAWN_PREFIX}/webgpu/src"
mkdir -p "${EMDAWN_PREFIX}/webgpu/include/webgpu"
mkdir -p "${EMDAWN_PREFIX}/webgpu/include/dawn"
mkdir -p "${EMDAWN_PREFIX}/webgpu_cpp/include/webgpu"
mkdir -p "${EMDAWN_PREFIX}/webgpu_cpp/include/dawn"

cp "${EMDAWN_SRC_ROOT}/src/emdawnwebgpu/pkg/emdawnwebgpu.port.py" "${EMDAWN_PREFIX}/"
cp "${EMDAWN_SRC_ROOT}/src/emdawnwebgpu/pkg/README.md" "${EMDAWN_PREFIX}/"
cp "${EMDAWN_SRC_ROOT}/third_party/emdawnwebgpu/pkg/webgpu/src/webgpu.cpp" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_SRC_ROOT}/third_party/emdawnwebgpu/pkg/webgpu/src/library_webgpu.js" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_SRC_ROOT}/third_party/emdawnwebgpu/pkg/webgpu/src/webgpu-externs.js" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_SRC_ROOT}/third_party/emdawnwebgpu/pkg/webgpu/src/LICENSE" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_GEN_ROOT}/library_webgpu_enum_tables.js" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_GEN_ROOT}/library_webgpu_generated_sig_info.js" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_GEN_ROOT}/library_webgpu_generated_struct_info.js" "${EMDAWN_PREFIX}/webgpu/src/"
cp "${EMDAWN_GEN_ROOT}/include/webgpu/"* "${EMDAWN_PREFIX}/webgpu/include/webgpu/"
cp "${EMDAWN_GEN_ROOT}/include/dawn/webgpu_cpp_print.h" "${EMDAWN_PREFIX}/webgpu/include/dawn/"
cp "${EMDAWN_GEN_ROOT}/include/webgpu/webgpu_cpp.h" "${EMDAWN_PREFIX}/webgpu_cpp/include/webgpu/"
cp "${EMDAWN_GEN_ROOT}/include/webgpu/webgpu_cpp_chained_struct.h" "${EMDAWN_PREFIX}/webgpu_cpp/include/webgpu/"
cp "${EMDAWN_GEN_ROOT}/include/webgpu/webgpu_enum_class_bitmasks.h" "${EMDAWN_PREFIX}/webgpu_cpp/include/webgpu/"
cp "${EMDAWN_GEN_ROOT}/include/webgpu/webgpu_glfw.h" "${EMDAWN_PREFIX}/webgpu_cpp/include/webgpu/"
cp "${EMDAWN_GEN_ROOT}/include/dawn/webgpu_cpp_print.h" "${EMDAWN_PREFIX}/webgpu_cpp/include/dawn/"

echo "✅ emdawnwebgpu package installed ✅"

# Install CMake config so consumers can use find_package(onnxruntime-wasm)
mkdir -p "${PREFIX}/lib/cmake/onnxruntime-wasm"
sed -e "s/@VERSION@/${PKG_VERSION}/g" -e "s/@THREADS@/${ORT_THREADS}/g" \
    "${RECIPE_DIR}/onnxruntime-wasmConfig.cmake" \
    > "${PREFIX}/lib/cmake/onnxruntime-wasm/onnxruntime-wasmConfig.cmake"

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/

echo "✅ onnxruntime-wasm CMake config installed ✅"
