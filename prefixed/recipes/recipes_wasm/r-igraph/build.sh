#!/bin/bash

set -eux

export LDFLAGS="$LDFLAGS -L$PREFIX/lib"

export PKG_CONFIG_PATH="$PREFIX/lib/pkgconfig"

sed -i.bak 's|\$(R_HOME)/bin/R|\$(BUILD_PREFIX)/bin/R|g' \
    "${BUILD_PREFIX}/lib/R/share/make/shlib.mk"

export UserNM=llvm-nm

$R CMD INSTALL $R_ARGS .
