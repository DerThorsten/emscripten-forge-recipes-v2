
mkdir build
cd build


# Configure step
cmake ${CMAKE_ARGS} ..             \
    -GNinja                        \
    -DCMAKE_BUILD_TYPE=Release     \
    -DCMAKE_PREFIX_PATH=$PREFIX    \
    -DRAPIDJSON_BUILD_DOC=OFF          \
    -DRAPIDJSON_BUILD_EXAMPLES=OFF          \
    -DRAPIDJSON_BUILD_TESTS=OFF          \
    -DCMAKE_INSTALL_PREFIX=$PREFIX 

# Build step
ninja install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/license.txt $PREFIX/share/licenses/$PKG_NAME/
