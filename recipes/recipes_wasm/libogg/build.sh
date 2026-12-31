#!/bin/bash
set -euo pipefail

autoreconf -fi

emconfigure ./configure \
  --prefix="${PREFIX}" \
  --host="${HOST}" \
  --disable-shared \
  --enable-static \
  --disable-dependency-tracking

emmake make -j"${CPU_COUNT:-1}"
emmake make install

# Relocatable pkg-config file
# (sed -i.bak: the form that both GNU sed and the sed of macOS take)
sed -i.bak -e 's|^prefix=.*|prefix=${pcfiledir}/../..|' \
  -e 's|^exec_prefix=.*|exec_prefix=${prefix}|' \
  -e 's|^libdir=.*|libdir=${exec_prefix}/lib|' \
  -e 's|^includedir=.*|includedir=${prefix}/include|' \
  "${PREFIX}/lib/pkgconfig/ogg.pc"

rm "${PREFIX}"/lib/pkgconfig/*.bak "${PREFIX}"/lib/*.la
rm -r "${PREFIX}"/share/doc

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
