#!/usr/bin/env bash

set -eux

# No OpenMP. Threads flavor: xgboost's own thread pool, and std::thread in
# dmlc-core (reading files).
if [[ -n "${EM_FORGE_THREADS:-}" ]]; then
  threads=1
else
  threads=0
fi

# No stack traces, no fopen64.
FLAGS="-DNDEBUG -DDMLC_USE_FOPEN64=0 -DDMLC_ENABLE_STD_THREAD=${threads} -DDMLC_LOG_STACK_TRACE=0"
export CFLAGS="${CFLAGS:-} ${EM_FORGE_SIDE_MODULE_CFLAGS} ${FLAGS}"
export CXXFLAGS="${CXXFLAGS:-} ${EM_FORGE_SIDE_MODULE_CFLAGS} ${FLAGS}"
export LDFLAGS="${LDFLAGS:-} ${EM_FORGE_SIDE_MODULE_LDFLAGS}"

# scikit-build-core reads CMAKE_ARGS (the compiler package sets the toolchain)
export CMAKE_GENERATOR="Unix Makefiles"
export CMAKE_ARGS="${CMAKE_ARGS} -DUSE_OPENMP=OFF -DUSE_THREADPOOL=${threads}"

# scikit-build-core gives `cmake -E capabilities` 5 seconds; the first start
# of a freshly installed cmake can take longer
cmake --version

# Stripping the installed .so files drops the dylink section needed to load them
$PYTHON -m pip install . ${PIP_ARGS} -Cinstall.strip=false -vv
