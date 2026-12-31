emconfigure ./configure \
    --enable-shared=no \
    --enable-static=yes \
    --prefix=$PREFIX

emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$RECIPE_DIR/LICENSE.txt" "$PREFIX/share/licenses/$PKG_NAME/"
