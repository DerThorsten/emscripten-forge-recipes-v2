cp $RECIPE_DIR/patches/CMakeLists.txt $SRC_DIR

# newer clang turns these legacy pointer casts into hard errors
export CFLAGS="${CFLAGS} -Wno-error=incompatible-pointer-types"

mkdir build && cd build

# CMAKE_C_FLAGS is passed again: on wasm64 CMAKE_ARGS sets it (to -m64), and
# cmake then no longer reads CFLAGS
cmake ${CMAKE_ARGS} -D CMAKE_INSTALL_PREFIX="$PREFIX" \
      -D CMAKE_C_FLAGS="${CFLAGS}" \
      -D CMAKE_BUILD_TYPE=Release \
      -D CMAKE_POLICY_VERSION_MINIMUM=3.5 \
      $SRC_DIR

make
make install

cp ./JxrEncApp.wasm $PREFIX/bin/
cp ./JxrDecApp.wasm $PREFIX/bin/

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$RECIPE_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
