#!/bin/bash

export CFLAGS="$CFLAGS -fPIC -fwasm-exceptions -I$PREFIX/include"
export LDFLAGS="$LDFLAGS -fwasm-exceptions -L$PREFIX/lib"
export AM_LDFLAGS="-static" # for executables

./autogen.sh

# Remove this from the copied file and use -shared only
# (sed -i.bak: the form that both GNU sed and the sed of macOS take)
sed -i.bak 's/-sSIDE_MODULE=2 //g' m4/libtool.m4

emconfigure ./configure \
    --prefix=$PREFIX \
    --host="$HOST" \
    --enable-shared \
    --enable-pcre2-16 \
    --enable-pcre2-32 || cat config.log

# Needs to be removed again from the generated file
sed -i.bak 's/-sSIDE_MODULE=2 //g' libtool

make -j${CPU_COUNT}
make install

# Install wasm files as well
cp ./pcre2*.wasm $PREFIX/bin

rm $PREFIX/lib/*.la

# the licenses of the static libraries, for the outputs: they do not see the
# host environment of this script, only the work folder and the new files
cp -r $PREFIX/share/licenses library-licenses

mkdir -p $PREFIX/share/licenses/libpcre2-static
cp $SRC_DIR/LICENCE.md $PREFIX/share/licenses/libpcre2-static/