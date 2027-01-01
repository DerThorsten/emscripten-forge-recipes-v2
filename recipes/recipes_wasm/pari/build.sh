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

if [ "$PKG_NAME" = "libpari" ]; then
    # The shared library: all of libpari.a, with gmp, readline and ncurses
    # inside. For what is made of several modules that all use PARI (the
    # Python extensions of passagemath-pari): linked with libpari.a each of
    # them has a PARI of its own, with its own stack.
    TERMLIBS="${PREFIX}/lib/libncurses.a"
    if [ -f "${PREFIX}/lib/libtinfo.a" ]; then
        TERMLIBS="${TERMLIBS} ${PREFIX}/lib/libtinfo.a"
    fi
    emcc -shared ${LDFLAGS} ${EM_FORGE_SIDE_MODULE_LDFLAGS:-} \
        -o "${PREFIX}/lib/libpari.so" \
        -Wl,--whole-archive libpari.a -Wl,--no-whole-archive \
        "${PREFIX}/lib/libgmp.a" "${PREFIX}/lib/libreadline.a" ${TERMLIBS}
    # Only the library, the headers and pari.desc (read when bindings are
    # generated). No programs, no links: this package is installed at runtime.
    rm "${PREFIX}/lib/libpari.a"
    rm -r "${PREFIX}"/bin/gp* "${PREFIX}/bin/tex2mail" "${PREFIX}"/share/man/man1/gp* \
        "${PREFIX}/share/man/man1/pari.1" "${PREFIX}/share/man/man1/tex2mail.1" \
        "${PREFIX}/share/pari/doc" "${PREFIX}/share/pari/examples" "${PREFIX}/share/pari/misc"
else
    cp gp-sta.js "${PREFIX}/bin/"
    cp gp-sta.wasm "${PREFIX}/bin/"

    mkdir -p $PREFIX/share/licenses/$PKG_NAME
    cp $SRC_DIR/COPYING $PREFIX/share/licenses/$PKG_NAME/
fi
