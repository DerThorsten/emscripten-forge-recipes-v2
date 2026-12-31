#!/bin/bash
set -ex

meson setup builddir \
    --default-library=static \
    --prefer-static \
    --prefix=$PREFIX \
    --cross-file=$MESON_CROSS_FILE

ninja -v -C builddir -j ${CPU_COUNT}
ninja -C builddir install -j ${CPU_COUNT}

# the license, for the packages this library is linked into
mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
