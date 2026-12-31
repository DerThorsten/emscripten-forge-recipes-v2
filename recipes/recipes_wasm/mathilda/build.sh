#!/bin/bash
set -e

sed -i.bak 's/-Werror=unused-function/-DFE_OVERFLOW=0/' makefile
sed -i.bak 's/-Wl,--no-undefined//' makefile
sed -i.bak 's/-lreadline/-lreadline -lncurses/' makefile

export PKG_CONFIG_PATH="${PREFIX}/lib/pkgconfig:${PKG_CONFIG_PATH:-}"

# BUILD_PLATFORM: the makefile takes it from `uname`; on a Mac it would use
# Homebrew and Apple's Accelerate for the wasm build.
MATHILDA_MAKE_FLAGS="BUILD_PLATFORM=Linux CC=emcc SYSTEM_PREFIX=\"$PREFIX\" PREFIX=\"$PREFIX\" USE_READLINE=0 USE_THREADS=0"

eval make -j${CPU_COUNT} $MATHILDA_MAKE_FLAGS all
eval make $MATHILDA_MAKE_FLAGS install

rm -f "$PREFIX"/lib/libmathilda*.so*

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
