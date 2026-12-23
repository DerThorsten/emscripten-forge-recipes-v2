#!/usr/bin/env bash
set -euxo pipefail

# -include ctime: interpolate.cc uses std::time without <ctime>, which the
# libc++ of emscripten 7 no longer brings in through other headers.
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
    CFLAGS="${CFLAGS:-}" \
    CXXFLAGS="${CXXFLAGS:-} -include ctime" \
    LDFLAGS="${LDFLAGS:-}"

emmake make -j8
emmake make install