#!/usr/bin/env bash
set -euxo pipefail

FLAGS=()
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    # the pool of a kernel; the test counts the threads that are started
    FLAGS+=(-DTHREADS -sPTHREAD_POOL_SIZE=4 -Wl,--wrap=pthread_create)
fi

em++ -O1 test_primecount.cpp -o test_primecount.js \
    -I"${PREFIX}/include" -L"${PREFIX}/lib" -lprimecount -lprimesieve \
    -sSTACK_SIZE=2mb -sINITIAL_MEMORY=256mb -sEXIT_RUNTIME=1 \
    ${FLAGS[@]+"${FLAGS[@]}"}
node test_primecount.js
