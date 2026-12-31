#!/bin/bash

cp $BUILD_PREFIX/share/gnuconfig/config.* .

emconfigure ./configure \
    CFLAGS="-fPIC" \
    --prefix=$PREFIX \
    --build=$BUILD \
    --host=$HOST \
    --disable-dependency-tracking \
    --disable-shared \
    --without-python \
    --without-crypto

emmake make -j ${CPU_COUNT:-3}
chmod 755 xslt-config
emmake make install

# Copy wasm file also
cp ./xsltproc/xsltproc.wasm $PREFIX/bin/

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/Copyright $PREFIX/share/licenses/$PKG_NAME/
