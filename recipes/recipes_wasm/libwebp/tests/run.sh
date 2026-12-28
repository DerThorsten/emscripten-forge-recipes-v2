#!/bin/bash
# Builds test_webp.c with the flags pkg-config gives, and runs it in node.
set -ex

export PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig" PKG_CONFIG_PATH=
test "$(pkg-config --variable=prefix libwebp)" -ef "$PREFIX"

FLAGS=(-O1 -sALLOW_MEMORY_GROWTH=1 -sENVIRONMENT=node,worker -sEXIT_RUNTIME=1 -Wl,--wrap=pthread_create)
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    # (main in a thread, so that it may block while a worker starts)
    FLAGS+=(-DTEST_THREADS -sPROXY_TO_PTHREAD)
fi

emcc tests/test_webp.c "${FLAGS[@]}" $(pkg-config --cflags --libs --static libwebp) -o test_webp.js
node test_webp.js

# the cmake config fits the pointer size of the platform
emcmake cmake ${CMAKE_ARGS} -S tests -B build_tests
