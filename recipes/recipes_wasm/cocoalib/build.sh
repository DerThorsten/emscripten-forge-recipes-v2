#!/usr/bin/env bash
set -euxo pipefail

# -include iterator: sources use std::back_inserter without <iterator>, which
# the libc++ of emscripten 7 no longer brings in through other headers.
# (-fPIC: configure only adds it itself when CXXFLAGS is empty)
CXXFLAGS="${CXXFLAGS:-} -fPIC -include iterator" \
CPPFLAGS="-I${PREFIX}/include" \
LDFLAGS="-L${PREFIX}/lib" \
emconfigure ./configure \
    --with-libgmp="${PREFIX}/lib/libgmp.a" \
    --only-cocoalib \
    --prefix="${PREFIX}"

# The Makefiles call the `ar` of the build machine, which writes no symbol
# index for wasm objects (on macOS the library came out empty).
find src -name Makefile -exec sed -i.bak 's/^\([[:space:]]*\)ar /\1emar /' {} +

emmake make library -j8
emmake make install

# Remove symlinks
rm -rf "${PREFIX}/include/CoCoA"
mv ${PREFIX}/include/CoCoA-* ${PREFIX}/include/CoCoA
rm $PREFIX/lib/libcocoa.a
mv $PREFIX/lib/libcocoa-*.a $PREFIX/lib/libcocoa.a

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/COPYRIGHT-full-text" "${PREFIX}/share/licenses/${PKG_NAME}/"
