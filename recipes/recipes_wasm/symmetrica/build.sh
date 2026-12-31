emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC -DFAST -DALLTRUE" \
    --prefix=${PREFIX} \
    --disable-shared

emmake make -j${CPU_COUNT}
emmake make install

# the license (in the README), for the packages this library is linked into
mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/README.md $PREFIX/share/licenses/$PKG_NAME/
