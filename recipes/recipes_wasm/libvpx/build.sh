#!/bin/bash
set -euo pipefail

THREADS=--disable-multithread
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    THREADS=--enable-multithread
fi

# The generic-gnu target has no assembly path, so no yasm/nasm is needed.
# CC/CXX/AR come from the emscripten activation (emcc/em++/emar).
./configure \
    --target=generic-gnu \
    ${THREADS} \
    --disable-runtime-cpu-detect \
    --disable-install-docs \
    --disable-install-bins \
    --disable-install-srcs \
    --disable-examples \
    --disable-tools \
    --disable-docs \
    --disable-unit-tests \
    --enable-vp8 \
    --enable-vp9 \
    --enable-vp9-highbitdepth \
    --enable-pic \
    --enable-static \
    --disable-shared \
    --prefix="${PREFIX}"

# llvm-strip produces malformed wasm archives; HAVE_GNU_STRIP=no makes the
# makefile copy libvpx_g.a to libvpx.a instead of stripping it.
make -j"${CPU_COUNT}" HAVE_GNU_STRIP=no
make install HAVE_GNU_STRIP=no

# Make the pkg-config file relocatable
# (sed -i.bak: the form that both GNU sed and the sed of macOS take)
sed -i.bak -e 's|^prefix=.*|prefix=${pcfiledir}/../..|' \
  -e 's|^libdir=.*|libdir=${prefix}/lib|' \
  -e 's|^includedir=.*|includedir=${prefix}/include|' \
  "${PREFIX}/lib/pkgconfig/vpx.pc"
rm "${PREFIX}/lib/pkgconfig/vpx.pc.bak"

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
