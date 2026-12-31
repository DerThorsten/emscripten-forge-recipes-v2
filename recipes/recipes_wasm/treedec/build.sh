#!/bin/bash

# Get an updated config.sub and config.guess
cp $BUILD_PREFIX/share/gnuconfig/config.* . || true

emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC" \
    CPPFLAGS="$CPPFLAGS -I$PREFIX/include" \
    --prefix=$PREFIX \
    --with-python=no \
    --enable-shared=no

make -j${CPU_COUNT}
make install

# the license, for the packages these headers are compiled into
mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
