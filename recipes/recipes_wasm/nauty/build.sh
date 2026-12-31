#!/usr/bin/env bash
set -euxo pipefail

CPPFLAGS="-I${PREFIX}/include" \
LDFLAGS="-L${PREFIX}/lib" \
emconfigure ./configure \
    --prefix="${PREFIX}" \
    --disable-shared

emmake make -j8
emmake make install

cp *.wasm "${PREFIX}/bin/"

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYRIGHT $PREFIX/share/licenses/$PKG_NAME/