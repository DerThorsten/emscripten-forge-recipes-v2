#!/bin/bash
set -e

# the test program again, with gsl loaded at runtime
emcc $CFLAGS test_gsl.c -I"$PREFIX/include" "$PREFIX/lib/libgsl.so" "$PREFIX/lib/libgslcblas.so" \
    $LDFLAGS -sMAIN_MODULE=2 -sALLOW_MEMORY_GROWTH=1 -sEXIT_RUNTIME=1 -o test_gsl.js
cp "$PREFIX/lib/libgsl.so" "$PREFIX/lib/libgslcblas.so" .
node test_gsl.js
