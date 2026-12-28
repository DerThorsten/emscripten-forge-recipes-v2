#!/bin/bash
# Test of libffi.a: test.c calls through libffi (call, variadic call,
# closures) and runs in node, once linked statically into the program and
# once as part of a shared library (a side module) that a main module without
# libffi loads with dlopen, as libpythonX.Y.so is used.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

# (exceptions and longjmp as in build.sh)
FLAGS=(-O2 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm -I"$PREFIX/include")
MAIN=(-sALLOW_MEMORY_GROWTH=1 -sNODERAWFS=1 -sENVIRONMENT=node -sEXIT_RUNTIME=1)

export PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig" PKG_CONFIG_PATH=

# (the stack functions: libffi asks for them with EM_JS_DEPS, which the
# linker reads too late to export what they need from the C library; malloc
# and free: its JS calls them; a closure takes a new slot of the table)
emcc "${FLAGS[@]}" "${MAIN[@]}" -DSTATIC "$HERE/main.c" "$HERE/test.c" \
    $(pkg-config --cflags --libs libffi) -o ffi_static.js \
    '-sDEFAULT_LIBRARY_FUNCS_TO_INCLUDE=$stackSave,$stackRestore,$stackAlloc' \
    -sEXPORTED_FUNCTIONS=_main,_malloc,_free -sALLOW_TABLE_GROWTH=1
node ffi_static.js

# (-mno-extended-const: as for libpythonX.Y.so, wasm-opt fails without it on
# wasm64 for a side module with EM_JS_DEPS)
emcc "${FLAGS[@]}" -fPIC -mno-extended-const -sSIDE_MODULE=1 "$HERE/test.c" \
    "$PREFIX/lib/libffi.a" -o libffitest.so
emcc "${FLAGS[@]}" "${MAIN[@]}" -sMAIN_MODULE=1 "$HERE/main.c" -o ffi_shared.js
node ffi_shared.js "$PWD/libffitest.so"
