#!/bin/bash
set -euo pipefail

FLAGS=()
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    # the pool of a kernel; the test counts the threads that are started
    FLAGS+=(-DTHREADS -sPTHREAD_POOL_SIZE=4 -Wl,--wrap=pthread_create)
fi

# Link against the installed static library and encode a few frames.
emcc -O1 test_x264.c \
  -I"${PREFIX}/include" \
  -L"${PREFIX}/lib" \
  -lx264 -lm \
  -sSTACK_SIZE=2mb -sINITIAL_MEMORY=256mb -sEXIT_RUNTIME=1 \
  ${FLAGS[@]+"${FLAGS[@]}"} \
  -o test_x264.js

node test_x264.js
