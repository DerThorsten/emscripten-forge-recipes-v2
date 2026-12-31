#!/bin/bash
set -ex

# thread support only in the threaded flavor (compiler emscripten-mt)
THREADS=--without-threads
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    THREADS=--with-threads
else
    export CFLAGS="$CFLAGS -DCMS_NO_PTHREADS=1"
fi

# only the library: tiff and jpeg are used by the command line tools
emconfigure ./configure \
    --prefix=$PREFIX \
    --host=$HOST \
    --disable-shared \
    --enable-static \
    $THREADS \
    --without-tiff \
    --without-jpeg

emmake make -j${CPU_COUNT}
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
