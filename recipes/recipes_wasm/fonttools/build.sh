#!/bin/bash
set -ex

# compile the optional cython extensions (cu2qu, qu2cu, ...)
export FONTTOOLS_WITH_CYTHON=1

${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation
