#!/bin/bash
set -euo pipefail

# opus has its buffers on the stack: the default of 64 KB is not enough
emcc -I"${PREFIX}/include" tests/test_opus.c "${PREFIX}/lib/libopus.a" -lm \
  -sSTACK_SIZE=2mb -sSTACK_OVERFLOW_CHECK=2 -o test_opus.js
node test_opus.js
