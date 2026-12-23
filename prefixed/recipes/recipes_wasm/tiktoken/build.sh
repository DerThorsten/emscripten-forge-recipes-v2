#!/bin/bash
set -euxo pipefail

cargo-bundle-licenses --format yaml --output THIRDPARTY.yml

# pyo3 knows the Python versions it was released for; 3.15 may be newer.
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
"${PYTHON}" -m pip install . ${PIP_ARGS}
