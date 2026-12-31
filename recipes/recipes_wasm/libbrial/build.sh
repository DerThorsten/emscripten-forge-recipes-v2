#!/usr/bin/env bash
set -euxo pipefail

# -include ctime: interpolate.cc uses std::time without <ctime>, which the
# libc++ of emscripten 7 no longer brings in through other headers.
# -O2: the default of configure, which is lost when the flags are set here.
emconfigure ./configure \
    --build=i686-pc-linux-gnu \
    --host=${HOST} \
    --disable-shared \
    --enable-static \
    --prefix="${PREFIX}" \
    --with-boost="${PREFIX}" \
    --without-boost-unit-test-framework \
    M4RI_CFLAGS="-I${PREFIX}/include" \
    M4RI_LIBS="-L${PREFIX}/lib -lm4ri" \
    CFLAGS="${CFLAGS:-} -O2" \
    CXXFLAGS="${CXXFLAGS:-} -O2 -include ctime" \
    LDFLAGS="${LDFLAGS:-}"

emmake make -j8
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
