#!/usr/bin/env bash
set -euxo pipefail

# No compiler for the build machine: only the tuning programs in src/ need
# one (gen_bb_mul_code), and configure's check program for it calls exit()
# without a declaration, which no current compiler accepts. src/ is not
# built (SUBDIRS below): nothing of it is installed.
sed -e '/^GF2X_PROG_CC_FOR_BUILD$/d' -e '/^GF2X_PROG_EXEEXT_FOR_BUILD$/d' configure.ac > configure.ac.new
mv configure.ac.new configure.ac

autoreconf -vfi

# Specific variables for cross-compilation
if [[ "$target_platform" == "emscripten-wasm32" ]]; then
    export CHOST="wasm32-unknown-linux" # wasm32-unknown-emscripten
    export ABI=32
elif [[ "$target_platform" == "emscripten-wasm64" ]]; then
    export CHOST="wasm64-unknown-linux" # wasm64-unknown-emscripten
    export ABI=64
else
    echo "Unsupported target_platform: $target_platform"
    exit 1
fi

emconfigure ./configure \
    --build="${BUILD}" \
    --host="${CHOST}" \
    --disable-shared \
    --prefix="${PREFIX}" \
    ABI="${ABI}"

emmake make -j${CPU_COUNT:-4} SUBDIRS="lowlevel . fft"
emmake make install SUBDIRS="lowlevel . fft"

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYING" "$PREFIX/share/licenses/$PKG_NAME/"
