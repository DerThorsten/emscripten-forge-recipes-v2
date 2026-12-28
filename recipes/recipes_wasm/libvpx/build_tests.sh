#!/bin/bash
set -euo pipefail

FLAGS=()
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    # the pool of a kernel; the test counts the threads that are started
    FLAGS+=(-DTHREADS -sPTHREAD_POOL_SIZE=4 -Wl,--wrap=pthread_create)
fi

# Compile and run a small program against the installed static library.
emcc -O1 test_vpx.c \
  -I"${PREFIX}/include" \
  -L"${PREFIX}/lib" \
  -lvpx -lm \
  -sSTACK_SIZE=2mb -sINITIAL_MEMORY=256mb -sEXIT_RUNTIME=1 \
  ${FLAGS[@]+"${FLAGS[@]}"} \
  -o test_vpx.js

node test_vpx.js
