#!/bin/bash

export CFLAGS="$CFLAGS -s SIDE_MODULE=1 -Wno-implicit-function-declaration -fwasm-exceptions"
export CXXFLAGS="$CXXFLAGS -s SIDE_MODULE=1 -fwasm-exceptions"
export LDFLAGS="$LDFLAGS -s SIDE_MODULE=1 -fwasm-exceptions"

${PYTHON} -m pip install . -vvv --no-deps --no-build-isolation \
    -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE"
