#!/usr/bin/env bash
set -e

# Setup toolchain
emscripten_root=$(em-config EMSCRIPTEN_ROOT)
toolchain_path="${emscripten_root}/cmake/Modules/Platform/Emscripten.cmake"

# Setup build arguments. overwriteProp.cmake makes the extension a side
# module (without it cmake links a static "shared" library, which the
# browser cannot load).
export CMAKE_BUILD_PARALLEL_LEVEL="${CPU_COUNT}"
export CMAKE_ARGS="${CMAKE_ARGS} -DEMSCRIPTEN=1 -DCMAKE_TOOLCHAIN_FILE=${toolchain_path} -DCMAKE_PROJECT_INCLUDE=${RECIPE_DIR}/overwriteProp.cmake"

# pybind11 is header-only and comes from the build environment
PYBIND11_DIR=$(${PYTHON} -c "import pybind11; print(pybind11.get_cmake_dir())")
export CMAKE_ARGS="${CMAKE_ARGS} -Dpybind11_DIR=${PYBIND11_DIR}"

# scikit-build-core gives cmake 5 seconds to answer; start it once before
cmake --version

${PYTHON} -m pip install . ${PIP_ARGS}

# _ext.so needs libawkward.so, and the loader looks for needed libraries
# in $PREFIX/lib, not next to the module
cp "${SP_DIR}/awkward_cpp/lib/libawkward.so" "${PREFIX}/lib/"
