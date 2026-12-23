#!/bin/bash
set -e

mkdir -p $PREFIX/bin

# The programs allocate more than the 16 MB a program starts with and keep
# large arrays on the stack (64 kB by default): without these flags every one
# stopped with "Aborted(OOM)", then with "memory access out of bounds".
export LDFLAGS="${LDFLAGS:-} -sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=16mb"
# With threads the initial memory is fixed and must hold the static data
# (wasm-ld: "initial memory too small"): the programs have large static arrays.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    export LDFLAGS="${LDFLAGS} -sINITIAL_MEMORY=256mb"
fi

emmake make CC="$CC" CFLAGS="$CFLAGS" all-dims

cp *.x $PREFIX/bin/
cp *.wasm $PREFIX/bin/
