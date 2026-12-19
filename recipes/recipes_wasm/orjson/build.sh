#!/bin/bash
set -euxo pipefail

# The sdist replaces crates.io with its vendored crates. In the threaded
# flavor cargo also builds std (rust-nightly's activation), whose crates are
# not vendored: let cargo fetch from crates.io (versions stay as in Cargo.lock).
if [[ -n "${EM_FORGE_THREADS:-}" ]]; then
    rm .cargo/config.toml
fi

# pyo3 knows the Python versions it was released for; 3.15 may be newer.
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
${PYTHON} -m pip install . ${PIP_ARGS}
