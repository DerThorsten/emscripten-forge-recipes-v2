#!/bin/bash

set -eux

export LDFLAGS="$LDFLAGS -L$PREFIX/lib"

export PKG_CONFIG_PATH="$PREFIX/lib/pkgconfig"

export UserNM=llvm-nm

$R CMD INSTALL $R_ARGS .
