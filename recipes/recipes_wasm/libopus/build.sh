#!/bin/bash
set -euo pipefail

# a config.sub that knows emscripten
autoreconf -fi

emconfigure ./configure \
  --prefix="${PREFIX}" \
  --host="${HOST}" \
  --disable-shared \
  --enable-static \
  --disable-dependency-tracking \
  --disable-asm \
  --disable-rtcd \
  --disable-intrinsics \
  --disable-doc \
  --disable-extra-programs \
  --disable-hardening

emmake make -j"${CPU_COUNT:-1}"
emmake make install

# Relocatable pkg-config file
# (sed -i.bak: the form that both GNU sed and the sed of macOS take)
sed -i.bak -e's|^prefix=.*|prefix=${pcfiledir}/../..|' \
  -e 's|^exec_prefix=.*|exec_prefix=${prefix}|' \
  -e 's|^libdir=.*|libdir=${exec_prefix}/lib|' \
  -e 's|^includedir=.*|includedir=${prefix}/include|' \
  "${PREFIX}/lib/pkgconfig/opus.pc"

rm "${PREFIX}"/lib/pkgconfig/*.bak "${PREFIX}"/lib/*.la

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
