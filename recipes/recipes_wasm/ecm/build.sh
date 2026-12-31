#!/usr/bin/env bash
set -euxo pipefail

autoreconf -vfi

export CPPFLAGS="-I${PREFIX}/include"
export CFLAGS="-O2"
if [ -z "${EM_FORGE_THREADS:-}" ]; then
    # keeps schoen_strass.c from using pthread TLS; with threads it is needed
    # (otherwise all threads share one temporary number)
    CFLAGS="${CFLAGS} -DTHREAD_SAFE_GT=0"
fi
export LDFLAGS="-L${PREFIX}/lib"
export CXXFLAGS="-std=c++11"

# No --with-gmp: with it, configure passes the path of libgmp.a and the whole
# file libgmp.a becomes a member of libecm.a. A Python module that links
# libecm.a fails then ("The file was not recognized as a valid object file").
emconfigure ./configure \
    --build=i686-pc-linux-gnu \
    --host=${HOST} \
    --disable-shared \
    --prefix="${PREFIX}"

# Only the library and bin/ecm: the other programs are not installed, and
# LucasChainGen does not link with threads (1.6 GB of static data, more than
# the fixed initial memory).
emmake make -j8 noinst_PROGRAMS=
emmake make install noinst_PROGRAMS=

cp ecm.wasm "${PREFIX}/bin"

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/COPYING" "${PREFIX}/share/licenses/${PKG_NAME}/"
