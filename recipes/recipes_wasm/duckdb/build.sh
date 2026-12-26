#!/bin/bash
set -euo pipefail

# Setup emscripten toolchain for scikit-build-core
emscripten_root=$(em-config EMSCRIPTEN_ROOT)
toolchain_path="${emscripten_root}/cmake/Modules/Platform/Emscripten.cmake"

# nanobind is in the build environment; cmake only looks in the host prefix
nanobind_cmake_dir=$(python -m nanobind --cmake_dir)

export CMAKE_ARGS="${CMAKE_ARGS} -DCMAKE_TOOLCHAIN_FILE=${toolchain_path} -DCMAKE_PROJECT_INCLUDE=${RECIPE_DIR}/overwriteProp.cmake -Dnanobind_DIR=${nanobind_cmake_dir}"

# DuckDB-specific CMake flags for wasm passed via scikit-build-core config settings
# wheel.py-api="": the full Python API, one build per Python version as before
# (upstream's default since 2.0 is one stable ABI wheel for Python >= 3.12)
${PYTHON} -m pip install . ${PIP_ARGS} \
  -Cbuild-dir="_build" \
  -Cwheel.py-api="" \
  -Ccmake.define.BUILD_EXTENSIONS="core_functions;parquet;json;autocomplete" \
  -Ccmake.define.BUILD_SHELL=OFF \
  -Ccmake.define.BUILD_UNITTESTS=OFF \
  -Ccmake.define.DISABLE_THREADS=ON \
  -Ccmake.define.WASM_ENABLED=ON \
  -Ccmake.define.ENABLE_EXTENSION_AUTOLOADING=OFF \
  -Ccmake.define.ENABLE_EXTENSION_AUTOINSTALL=OFF \
  -Ccmake.define.CMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF
