#!/usr/bin/env bash

set -eux

export FLAGS="-DNDEBUG -fPIC -fwasm-exceptions"
export CFLAGS="${CFLAGS:-} ${FLAGS}"
export CXXFLAGS="${CXXFLAGS:-} ${FLAGS}"
export LDFLAGS="${LDFLAGS:-} -shared -fwasm-exceptions"

export CMAKE_BUILD_PARALLEL_LEVEL="${CPU_COUNT}"
export CMAKE_ARGS="${CMAKE_ARGS:-} -DCMAKE_STRIP=FALSE -DCMAKE_SHARED_MODULE_PREFIX="

# One thread unless the `threads` option asks for more. By default HiGHS
# starts a thread per two cores at the first solve and never gives them
# back; the pthread pool of the runtime is small and fixed (pyjs: 4).
export CMAKE_ARGS="${CMAKE_ARGS} -DHIGHS_NO_DEFAULT_THREADS=ON"

$PYTHON -m pip install . --no-deps --no-build-isolation ${PIP_ARGS} -vv
