#!/bin/bash
set -euxo pipefail

# pyo3 knows the Python versions it was released for; 3.15 may be newer.
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
# Built without the engine's `threads` feature in both flavors: the extension
# runs each call on the calling thread (patch 0002).
export MATURIN_PEP517_ARGS="--no-default-features --features cofactors,checker"

cd python
"${PYTHON}" -m pip install . ${PIP_ARGS} -vvv
