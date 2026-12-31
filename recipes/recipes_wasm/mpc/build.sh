emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC" \
    --with-gmp="${PREFIX}" \
    --with-mpfr="${PREFIX}" \
    --prefix=${PREFIX} \
    --disable-shared

emmake make -j${CPU_COUNT}
emmake make install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/COPYING.LESSER $PREFIX/share/licenses/$PKG_NAME/