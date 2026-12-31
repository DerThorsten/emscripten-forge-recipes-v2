#!/bin/bash
set -e

# -fPIC: the library is linked into libpython, which embedders link into an
# emscripten MAIN_MODULE
emconfigure ./configure --prefix="${PREFIX}" --disable-shared \
    CFLAGS="${CFLAGS} -fPIC" CXXFLAGS="${CXXFLAGS} -fPIC"
# (libmpdec++ hardcodes -pthread: emcc removes it in the no-threads flavor)
emmake make -j"${CPU_COUNT}"
emmake make install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYRIGHT.txt $PREFIX/share/licenses/$PKG_NAME/
