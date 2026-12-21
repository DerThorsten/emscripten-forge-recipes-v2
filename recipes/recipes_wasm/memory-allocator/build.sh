#!/bin/bash
set -e

# c_thread_count=0: meson adds no thread flags of its own (the threaded
# compiler package adds -pthread itself)
${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation \
          -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE" \
          -Csetup-args="-Dc_thread_count=0"
