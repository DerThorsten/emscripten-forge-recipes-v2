#!/bin/bash

set -eux

# Threaded flavor: flang has no -pthread, so ask for what -pthread means for
# wasm. The libraries are Fortran only; without this nothing in them would be
# compiled for threads.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    FFLAGS="$FFLAGS -Xflang -target-feature -Xflang +atomics -Xflang -target-feature -Xflang +bulk-memory"
fi

emcmake cmake -S . -B _build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCBLAS=ON \
    -DLAPACKE=OFF \
    -DBUILD_TESTING=OFF \
    -DCMAKE_Fortran_PREPROCESS=yes \
    -DCMAKE_Fortran_COMPILER=$FC \
    -DCMAKE_Fortran_FLAGS="$FFLAGS $FINTRINSIC_MODS" \
    -DCMAKE_INSTALL_LIBDIR="lib" \
    -DCMAKE_INSTALL_PREFIX=$PREFIX

$(which cmake) --build _build
$(which cmake) --install _build

# one folder per output, see `files` in recipe.yaml
for name in libblas-static libcblas-static liblapack-static; do
    mkdir -p "$PREFIX/share/licenses/$name"
    cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$name/"
done
