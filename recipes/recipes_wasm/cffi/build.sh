#!/bin/bash

# (-mno-extended-const: libffi has JS functions (EM_JS_DEPS); without it
# wasm-opt fails on wasm64, as for libpythonX.Y.so)
LDFLAGS="$LDFLAGS $EM_FORGE_SIDE_MODULE_LDFLAGS -mno-extended-const"
CFLAGS="$CFLAGS $EM_FORGE_SIDE_MODULE_CFLAGS -mno-extended-const"

export LDFLAGS
export CFLAGS


ARCHFLAGS="" ${PYTHON} -m pip install . --verbose
