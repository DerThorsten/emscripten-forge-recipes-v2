#!/bin/bash
set -e

emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC" \
    --prefix=${PREFIX} \
    --disable-shared
emmake make -j${CPU_COUNT}
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYING" "$PREFIX/share/licenses/$PKG_NAME/"
