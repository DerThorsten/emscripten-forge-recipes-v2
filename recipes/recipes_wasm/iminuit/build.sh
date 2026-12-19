#!/usr/bin/env bash

# Setup toolchain
emscripten_root=$(em-config EMSCRIPTEN_ROOT)
toolchain_path="${emscripten_root}/cmake/Modules/Platform/Emscripten.cmake"

# Setup build arguments
export CMAKE_BUILD_PARALLEL_LEVEL="${CPU_COUNT}"
export CMAKE_ARGS="${CMAKE_ARGS} -DCMAKE_TOOLCHAIN_FILE=${toolchain_path} -DCMAKE_PROJECT_INCLUDE=${RECIPE_DIR}/overwriteProp.cmake"

# pybind11 is header-only and comes from the build environment (the
# conda-forge package cannot be installed for emscripten); cmake only looks
# in $PREFIX, so it is told where pybind11's cmake files are.
PYBIND11_DIR=$(${PYTHON} -c "import pybind11; print(pybind11.get_cmake_dir())")
export CMAKE_ARGS="${CMAKE_ARGS} -Dpybind11_DIR=${PYBIND11_DIR}"

# scikit-build-core gives `cmake -E capabilities` 5 seconds and then fails
# with "Could not find CMake"; the first start of a freshly installed cmake
# can take longer on a busy machine, so start it once before.
cmake --version

$PYTHON -m pip install . ${PIP_ARGS}
