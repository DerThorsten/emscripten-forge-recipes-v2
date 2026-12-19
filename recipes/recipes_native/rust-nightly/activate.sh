#!/bin/bash

echo "[rust-nightly] Activating..."

case "${target_platform:-emscripten-wasm32}" in
  emscripten-wasm64)
    export CARGO_BUILD_TARGET=wasm64-unknown-emscripten
    ;;
  *)
    export CARGO_BUILD_TARGET=wasm32-unknown-emscripten
    ;;
esac

export OPENSSL_DIR=$PREFIX/lib
export WASM32_UNKNOWN_EMSCRIPTEN_OPENSSL_LIB_DIR=$PREFIX/lib
export WASM32_UNKNOWN_EMSCRIPTEN_OPENSSL_DIR=$PREFIX/lib
export WASM32_UNKNOWN_EMSCRIPTEN_OPENSSL_INCLUDE_DIR=$PREFIX/include
export WASM64_UNKNOWN_EMSCRIPTEN_OPENSSL_LIB_DIR=$PREFIX/lib
export WASM64_UNKNOWN_EMSCRIPTEN_OPENSSL_DIR=$PREFIX/lib
export WASM64_UNKNOWN_EMSCRIPTEN_OPENSSL_INCLUDE_DIR=$PREFIX/include

export PYO3_CROSS=1
export PYO3_PYTHON=python
export PYO3_CROSS_PYTHON_VERSION=$PY_VER
export PYO3_CROSS_LIB_DIR=$PREFIX/lib
export PYO3_CROSS_INCLUDE_DIR=$PREFIX/include

# To enable wasm-exceptions set RUSTFLAGS=$RUST_WASM_EXCEPTIONS
# Not all packages require this and sometimes it causes problems
export RUST_WASM_EXCEPTIONS="-Z emscripten-wasm-eh -C panic=abort"

export LDFLAGS="$LDFLAGS -L${PREFIX}/lib"

# Threaded flavor (EM_FORGE_THREADS, set by emscripten-mt, whose activation
# runs before this one: this file is named activate_zz-*). Rust's prebuilt
# std for emscripten has no atomics and wasm-ld refuses to put it into shared
# memory, so std is built from rust-src. Only for the emscripten targets, not
# for build scripts and proc macros. A recipe that sets RUSTFLAGS replaces these.
if [ "${EM_FORGE_THREADS:-}" = "1" ]; then
    export CARGO_UNSTABLE_BUILD_STD=std,panic_abort
    export CARGO_TARGET_WASM32_UNKNOWN_EMSCRIPTEN_RUSTFLAGS="${CARGO_TARGET_WASM32_UNKNOWN_EMSCRIPTEN_RUSTFLAGS:-} -C target-feature=+atomics,+bulk-memory"
    export CARGO_TARGET_WASM64_UNKNOWN_EMSCRIPTEN_RUSTFLAGS="${CARGO_TARGET_WASM64_UNKNOWN_EMSCRIPTEN_RUSTFLAGS:-} -C target-feature=+atomics,+bulk-memory"
fi

echo "[rust-nightly] Activation complete (target: $CARGO_BUILD_TARGET)."
