#!/usr/bin/env bash
set -e

# Setup toolchain
emscripten_root=$(em-config EMSCRIPTEN_ROOT)
toolchain_path="${emscripten_root}/cmake/Modules/Platform/Emscripten.cmake"

# CMakeLists.txt adds -pthread on UNIX: the compiler of the no-threads flavor
# removes it, the threaded flavor keeps it.

# Shared libraries must be built as side modules
export CFLAGS="$CFLAGS $EM_FORGE_SIDE_MODULE_CFLAGS"
export CXXFLAGS="$CXXFLAGS $EM_FORGE_SIDE_MODULE_CFLAGS"
export LDFLAGS="$LDFLAGS $EM_FORGE_SIDE_MODULE_LDFLAGS"

# Setup build arguments
export CMAKE_GENERATOR="Unix Makefiles"
export CMAKE_ARGS="${CMAKE_ARGS} -DEMSCRIPTEN=1 -DUSE_OPENMP=OFF -DCMAKE_TOOLCHAIN_FILE=${toolchain_path}"

# scikit-build-core gives `cmake -E capabilities` 5 seconds and then fails
# with "Could not find CMake"; the first start of a freshly installed cmake
# can take longer on a busy machine, so start it once before.
cmake --version

# Stripping the installed .so files drops the dylink section needed to load them
$PYTHON -m pip install . ${PIP_ARGS} -Cinstall.strip=false -vv
