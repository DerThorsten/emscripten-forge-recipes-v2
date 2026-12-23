#!/bin/bash

set -eux

# Does not build until flang can compile COMMON blocks for wasm (arpack has
# two: debug, timing): "common symbols are not yet implemented for Wasm".

# Remove when flang's activation sets the thread flags.
# Threaded flavor: flang has no -pthread, so ask for what -pthread means for
# wasm. The library is Fortran only; without this nothing in it would be
# compiled for threads.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    FFLAGS="$FFLAGS -Xflang -target-feature -Xflang +atomics -Xflang -target-feature -Xflang +bulk-memory"
fi

emcmake cmake -S . -B _build \
    ${CMAKE_ARGS:-} \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DCMAKE_PREFIX_PATH=$PREFIX \
    -DCMAKE_FIND_ROOT_PATH=$PREFIX \
    -DCMAKE_Fortran_COMPILER=$FC \
    -DCMAKE_Fortran_FLAGS="$FFLAGS $FPICFLAGS $FINTRINSIC_MODS" \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
    -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY \
    -DBUILD_SHARED_LIBS=OFF \
    -DMPI=OFF \
    -DICB=ON \
    -DEIGEN=OFF \
    -DPYTHON3=OFF \
    -DEXAMPLES=OFF \
    -DTESTS=OFF

$(which cmake) --build _build -j${CPU_COUNT:-3}
$(which cmake) --install _build
