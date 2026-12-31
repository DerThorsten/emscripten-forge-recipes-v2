#!/bin/bash


mkdir -p $PREFIX/include
cp -r src/raygui.h $PREFIX/include

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/$PKG_NAME/
