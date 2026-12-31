#!/usr/bin/env bash
set -euxo pipefail

# Satisfy the hardcoded '#include "cdd/... "' by symlinking locally
ln -s "${PREFIX}/include/cddlib" ./cdd

# -O2: configure's default, which it drops when CXXFLAGS is set.
# -fdelayed-template-parsing: forgive legacy C++ template and access rules
export CXXFLAGS="${CXXFLAGS:-} -O2 -std=c++11 -fdelayed-template-parsing -fPIC"

export CPPFLAGS="-I${PREFIX}/include -I${PREFIX}/include/cddlib"
export LDFLAGS="${LDFLAGS:-} -L${PREFIX}/lib"

emconfigure ./configure \
    --build=${BUILD} \
    --host=${HOST} \
    --disable-shared \
    --enable-static \
    --prefix="${PREFIX}"

emmake make -j${CPU_COUNT}
emmake make install MKINSTALLDIRS="mkdir -p"

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
