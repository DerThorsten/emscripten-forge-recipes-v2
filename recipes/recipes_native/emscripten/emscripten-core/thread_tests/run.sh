#!/bin/bash
# Thread tests of the emscripten-core patches that need a running program
# (node). A program that waits forever is stopped after 60 seconds.
set -ex
cd "$(dirname "$0")"

run() {
    python -c "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:], timeout=60).returncode)" node "$@"
}

# patch 0021
emcc -pthread thread_start_fails.c -o thread_start_fails.js \
    -sPTHREAD_POOL_SIZE=2 -sALLOW_MEMORY_GROWTH=1 -sEXIT_RUNTIME=1
run thread_start_fails.js | grep PASS

# patch 0022: libneeds.so needs libneeded.so, found through the rpath; both
# only exist in the file system of the main thread
emcc -pthread -fPIC -sSIDE_MODULE=1 needed.c -o libneeded.so
emcc -pthread -fPIC -sSIDE_MODULE=1 needs.c libneeded.so -Wl,-rpath,/lib -o libneeds.so
emcc -pthread thread_dlopen.c -o thread_dlopen.js \
    -sMAIN_MODULE=1 -sPTHREAD_POOL_SIZE=4 -sEXIT_RUNTIME=1 \
    --embed-file libneeded.so@/lib/libneeded.so --embed-file libneeds.so@/lib/libneeds.so
# (not from this folder: node would find the libraries on disk)
mkdir -p elsewhere
cd elsewhere
run ../thread_dlopen.js | grep PASS
