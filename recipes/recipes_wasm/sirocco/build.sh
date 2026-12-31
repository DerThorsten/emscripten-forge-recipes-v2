#!/usr/bin/env bash
set -euxo pipefail

autoreconf --install

emconfigure ./configure \
    --prefix="${PREFIX}" \
    --disable-shared \
    --enable-static \
    CPPFLAGS="-I${PREFIX}/include" \
    LDFLAGS="-L${PREFIX}/lib"

emmake make

emmake make install

# the license, for the packages this library is linked into
mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
