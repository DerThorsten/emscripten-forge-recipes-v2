#!/usr/bin/env bash
set -euxo pipefail

CPPFLAGS="-I${PREFIX}/include" \
LDFLAGS="-L${PREFIX}/lib" \
CXXFLAGS="-std=c++11" \
emconfigure ./configure \
    --host="${HOST}" \
    --with-gmp="${PREFIX}" \
    --without-archnative \
    --disable-shared \
    --enable-static \
    --prefix="${PREFIX}"

emmake make -j8
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/Licence_CeCILL-B_V1-en.txt" "$PREFIX/share/licenses/$PKG_NAME/"
