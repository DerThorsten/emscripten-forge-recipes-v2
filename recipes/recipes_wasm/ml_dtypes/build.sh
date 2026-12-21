#!/usr/bin/env bash
set -euxo pipefail

export CMAKE_GENERATOR="Unix Makefiles"
export CMAKE_BUILD_PARALLEL_LEVEL="${CPU_COUNT}"

# scikit-build-core gives cmake 5 seconds to answer; start it once first.
cmake --version

# Preserve the dylink metadata required to load the Wasm extension.
${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation -Cinstall.strip=false
