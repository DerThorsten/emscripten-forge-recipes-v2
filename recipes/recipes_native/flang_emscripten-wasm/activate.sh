#!/bin/bash

export FC=flang
export F77=flang
export F90=flang
export F95=flang
export F18=flang
export FLANG=flang

export TARGET_TRIPLE="${WASM_TARGET}"
export FFLAGS="--target=${WASM_TARGET}"
# Threaded flavor (EM_FORGE_THREADS, set by emscripten-mt, whose activation
# runs before this one: this file is named activate_zz-*). flang has no
# -pthread, so ask for what -pthread means for wasm.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    export FFLAGS="${FFLAGS} -Xflang -target-feature -Xflang +atomics -Xflang -target-feature -Xflang +bulk-memory"
fi
export FPICFLAGS="-fPIC"
export FCLIBS="-lflang_rt.runtime"

# Intrinsic .mod files (iso_c_binding, etc.) from libflang when installed.
for FINTRINSIC_PATH in "$PREFIX"/lib/clang/*/finclude/flang/"$TARGET_TRIPLE"; do
  if [ -d "$FINTRINSIC_PATH" ]; then
    export FINTRINSIC_MODS="-fintrinsic-modules-path $FINTRINSIC_PATH"
    break
  fi
done
