#!/bin/bash
set -e

emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC" \
    --prefix=${PREFIX} \
    --disable-shared
emmake make -j${CPU_COUNT}
emmake make install

# gsl's libtool makes no shared libraries for emscripten
emcc -shared ${LDFLAGS} ${EM_FORGE_SIDE_MODULE_LDFLAGS} -o "$PREFIX/lib/libgslcblas.so" \
    -Wl,--whole-archive "$PREFIX/lib/libgslcblas.a" -Wl,--no-whole-archive
emcc -shared ${LDFLAGS} ${EM_FORGE_SIDE_MODULE_LDFLAGS} -o "$PREFIX/lib/libgsl.so" \
    -Wl,--whole-archive "$PREFIX/lib/libgsl.a" -Wl,--no-whole-archive \
    "$PREFIX/lib/libgslcblas.so"

mkdir -p "$PREFIX/share/licenses/gsl-static"
cp "$SRC_DIR/COPYING" "$PREFIX/share/licenses/gsl-static/"
