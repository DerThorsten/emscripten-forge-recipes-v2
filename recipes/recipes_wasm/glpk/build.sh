#!/bin/bash

CFLAGS="-fPIC" emconfigure ./configure  --prefix=$PREFIX --host="${HOST}"
emmake make -j ${CPU_COUNT:-3} install


rm -r $PREFIX/bin/glpsol

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYING" "$SRC_DIR/README" "$PREFIX/share/licenses/$PKG_NAME/"
