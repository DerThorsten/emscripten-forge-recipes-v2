#!/bin/bash
set -euxo pipefail

# warm-up: scikit-build-core gives `cmake -E capabilities` 5 seconds, the first
# start of a freshly installed cmake can take longer
cmake --version

# CMAKE_ARGS (from the compiler package) carries the emscripten toolchain;
# scikit-build-core reads it from the environment.
export CMAKE_ARGS="${CMAKE_ARGS:-} -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_OSX_ARCHITECTURES="

# Keep the dylink section: stripping makes the side modules unloadable.
${PYTHON} -m pip install . -vv --no-deps --no-build-isolation -Cinstall.strip=false
