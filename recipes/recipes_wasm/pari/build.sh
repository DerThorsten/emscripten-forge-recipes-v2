#!/usr/bin/env bash
set -euxo pipefail

export CPPFLAGS="-I${PREFIX}/include"
export LDFLAGS="${LDFLAGS} -L${PREFIX}/lib"
export CXXFLAGS="${CXXFLAGS:-} -std=c++11"

emconfigure ./Configure \
    --host=${HOST} \
    --prefix="${PREFIX}" \
    --disable-mmap \
    --with-gmp="${PREFIX}" \
    --with-readline-lib="${PREFIX}/lib/libreadline.a" \
    --with-readline-include="${PREFIX}/include/readline" \
    --with-ncurses-lib="${PREFIX}/lib/libncurses.a" \
    --static \
    --graphic=none

cd Oemscripten-wasm*

# The generated Makefile hard-codes RANLIB=ranlib, which can't index wasm objects,
# and AR=ar, which on macOS writes an archive that is not one of wasm objects
emmake make all -j${CPU_COUNT:-4} AR=emar RANLIB=emranlib
emmake make install AR=emar RANLIB=emranlib

cp gp-sta.js "${PREFIX}/bin/"
cp gp-sta.wasm "${PREFIX}/bin/"

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
