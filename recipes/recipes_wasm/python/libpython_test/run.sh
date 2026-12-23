#!/bin/bash
# Test of the `libpython` package: links main.c, a main module WITHOUT Python,
# and lets it dlopen $PREFIX/lib/libpythonX.Y.so and run the *.py files of
# this folder in node. usage: PY_VER=3.14 bash libpython_test/run.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

# The link flags of R's main module (r-base/config.site), the embedder this
# library is for. NODERAWFS: the files of $PREFIX are read from disk.
FLAGS=(
    -O2
    -fwasm-exceptions
    -sSUPPORT_LONGJMP=wasm
    -sMAIN_MODULE=1
    -sSTACK_SIZE=5MB
    -sALLOW_MEMORY_GROWTH=1
    -sFORCE_FILESYSTEM=1
    -sERROR_ON_UNDEFINED_SYMBOLS=0
    -lc++
    -lc++abi
    -sNODERAWFS=1
    -sENVIRONMENT=node
    -sEXIT_RUNTIME=1
)
TESTS=("$HERE"/a_basic.py "$HERE"/b_emjs.py "$HERE"/c_ctypes.py "$HERE"/d_sqlite.py)

# Threaded flavor (compiler emscripten-mt, -pthread comes from EMCC_CFLAGS):
# python runs on the main thread, which cannot wait for new workers to start,
# so the threads of the test come from the pool.
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    FLAGS+=(-sPTHREAD_POOL_SIZE=4)
    TESTS+=("$HERE"/e_threads.py)
fi

emcc "${FLAGS[@]}" "$HERE/main.c" -o libpython_test_main.js
ls -l libpython_test_main.wasm "$PREFIX/lib/libpython${PY_VER}.so"

# (PATH: in node, system() would start a real shell on this machine)
NODE="$(command -v node)"
env PATH=/nonexistent "$NODE" libpython_test_main.js \
    "$PREFIX/lib/libpython${PY_VER}.so" "$PREFIX" "${TESTS[@]}"
