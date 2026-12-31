#!/bin/bash
set -euo pipefail

# x264's own config.sub does not know the emscripten triplets
cp "${BUILD_PREFIX}/share/gnuconfig/config.sub" .

THREADS=--disable-thread
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    THREADS=
fi

# CC, AR and RANLIB come from the compiler activation; x264's configure has no
# options for them. --disable-asm removes the dependency on nasm.
./configure \
    --prefix="${PREFIX}" \
    --host="${HOST}" \
    --disable-cli \
    --disable-asm \
    --disable-opencl \
    ${THREADS} \
    --disable-lavf \
    --disable-swscale \
    --disable-bashcompletion \
    --enable-static \
    --enable-pic \
    --bit-depth=8

# configure turns threads off without an error when its check fails
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    grep -q "define HAVE_THREAD 1" config.h
fi

make -j"${CPU_COUNT:-1}"
make install

# Make the pkg-config file relocatable.
# (sed -i.bak: the form that both GNU sed and the sed of macOS take)
sed -i.bak -e 's|^prefix=.*|prefix=${pcfiledir}/../..|' \
  -e 's|^exec_prefix=.*|exec_prefix=${prefix}|' \
  -e 's|^libdir=.*|libdir=${exec_prefix}/lib|' \
  -e 's|^includedir=.*|includedir=${prefix}/include|' \
  -e 's|-L[^ ]*/lib|-L${libdir}|g' \
  -e 's|^Cflags: -I[^ ]*|Cflags: -I${includedir}|' \
  "${PREFIX}/lib/pkgconfig/x264.pc"
rm "${PREFIX}/lib/pkgconfig/x264.pc.bak"

# the license, for the packages this library is linked into
mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/COPYING" "${PREFIX}/share/licenses/${PKG_NAME}/"
