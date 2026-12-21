#!/bin/bash
set -euxo pipefail

# Added to the per-target flags, not to RUSTFLAGS: with RUSTFLAGS set cargo
# ignores the per-target ones, which carry the thread flags of rust-nightly.
LINK_FLAGS="\
    -C link-arg=-sALLOW_MEMORY_GROWTH=1 \
    -C link-arg=-sEXIT_RUNTIME=1 \
    -C link-arg=-sEXPORTED_FUNCTIONS=_main,_raise \
    -C link-arg=-sEXPORTED_RUNTIME_METHODS=FS,ENV,PROXYFS,TTY \
    -C link-arg=-sFORCE_FILESYSTEM=1 \
    -C link-arg=-sMODULARIZE=1 \
    -C link-arg=-lproxyfs.js \
    "
export CARGO_TARGET_WASM32_UNKNOWN_EMSCRIPTEN_RUSTFLAGS="${CARGO_TARGET_WASM32_UNKNOWN_EMSCRIPTEN_RUSTFLAGS:-} ${LINK_FLAGS}"
export CARGO_TARGET_WASM64_UNKNOWN_EMSCRIPTEN_RUSTFLAGS="${CARGO_TARGET_WASM64_UNKNOWN_EMSCRIPTEN_RUSTFLAGS:-} ${LINK_FLAGS}"

# Let the pcre2-sys build script use pkg-config when cross-compiling, so that
# it finds the pcre2-static package rather than building its bundled PCRE2.
export PKG_CONFIG_ALLOW_CROSS=1
export PKG_CONFIG_PATH=$PREFIX/lib/pkgconfig

# Stop ripgrep's build script picking up the git revision of the enclosing recipes repo.
export GIT_CEILING_DIRECTORIES=$(dirname $SRC_DIR)

# CARGO_BUILD_TARGET is set by the rust-nightly activation script.
# Optimise for size rather than speed.
cargo build --profile release-lto --features pcre2 --config 'profile.release-lto.opt-level="z"'

mkdir -p $PREFIX/bin
# cargo does not always copy rg.wasm to the top-level output directory.
OUT_DIR=$(dirname $(find target/$CARGO_BUILD_TARGET/release-lto -name rg.wasm | head -1))
cp $OUT_DIR/rg.js $OUT_DIR/rg.wasm $PREFIX/bin/
