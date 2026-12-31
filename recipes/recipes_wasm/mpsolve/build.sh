#!/usr/bin/env bash
set -euxo pipefail

# Made again from the patched grammar (patches/0001)
rm -f \
  src/libmps/monomial/yacc-parser.c \
  src/libmps/monomial/yacc-parser.h
export YACC="bison -y"

export CPPFLAGS="${CPPFLAGS:-} -I${PREFIX}/include"
export LDFLAGS="${LDFLAGS:-} -L${PREFIX}/lib"
# -O2: configure's default, which it drops when these are set
export CXXFLAGS="${CXXFLAGS:-} -O2 -std=c++11 -fPIC"
export CFLAGS="${CFLAGS:-} -O2 -Wno-implicit-function-declaration -fPIC"

# disable_examples=xyes: configure compares with this value to leave out its
# Python module, --disable-examples does not set it
disable_examples=xyes emconfigure ./configure \
    --build=${BUILD} \
    --host=${HOST} \
    --disable-shared \
    --enable-static \
    --disable-examples \
    --disable-ui \
    --disable-documentation \
    --prefix="${PREFIX}"

emmake make -j${CPU_COUNT:-4}
emmake make install

# The package is the static library; the MPSolve command-line program is not
# part of it.
rm -rf "${PREFIX}/bin/mpsolve" "${PREFIX}/bin/mpsolve.wasm"

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
