#!/usr/bin/env bash
set -euxo pipefail

./autogen.sh

CPPFLAGS="-I${PREFIX}/include" \
LDFLAGS="-L${PREFIX}/lib" \
CXXFLAGS="-std=gnu++17" \
emconfigure ./configure \
    --host="${HOST}" \
    --with-gtest=no \
    --disable-shared \
    --enable-static \
    --prefix="${PREFIX}" \
    MEMTAILOR_CFLAGS="-I${PREFIX}/include" \
    MEMTAILOR_LIBS="-L${PREFIX}/lib -lmemtailor"

emmake make -j8
emmake make install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/lgpl-2.0.txt $SRC_DIR/lgpl-2.1.txt $SRC_DIR/lgpl-3.0.txt $PREFIX/share/licenses/$PKG_NAME/
