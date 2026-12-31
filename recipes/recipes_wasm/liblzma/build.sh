#!/bin/bash

# multi-threaded compression only in the threaded flavor (compiler
# emscripten-mt); -pthread itself comes from the compiler package
THREADS=--disable-threads
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    THREADS=--enable-threads=posix
fi

emconfigure ./configure \
        CFLAGS="-fPIC" \
        CXXFLAGS="-fPIC" \
        $THREADS \
        --disable-xz \
        --disable-xzdec \
        --disable-lzmadec \
        --disable-lzmainfo \
        --disable-lzma-links \
        --disable-scripts \
        --disable-doc \
        --enable-shared=no \
        --disable-dependency-tracking \
        --prefix=${PREFIX}

emmake make -j 2
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYING" "$PREFIX/share/licenses/$PKG_NAME/"
