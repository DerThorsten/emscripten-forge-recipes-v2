#!/bin/bash
set -euo pipefail

em++ -std=c++20 -O1 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm \
    -I"${PREFIX}/include" test_linalg.cpp "${PREFIX}/lib/libopenblas.so" \
    -sMAIN_MODULE=2 -sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=8MB \
    -sENVIRONMENT=node,worker -sEXIT_RUNTIME=1 -o test_linalg.js
cp "${PREFIX}/lib/libopenblas.so" .
node test_linalg.js
