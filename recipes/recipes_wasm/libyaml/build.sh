#!/bin/bash

CFLAGS="-fPIC" emcmake cmake . \
  -DCMAKE_INSTALL_PREFIX=$PREFIX \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  ${CMAKE_ARGS}
emmake make -j ${CPU_COUNT:-3}
emmake make install

mkdir -p $PREFIX/share/licenses/$PKG_NAME
cp $SRC_DIR/License $PREFIX/share/licenses/$PKG_NAME/
