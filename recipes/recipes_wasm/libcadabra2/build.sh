#!/usr/bin/env bash
set -euxo pipefail

# gmpxx.h and the boost headers
export CXXFLAGS="${CXXFLAGS:-} -I${PREFIX}/include"

# cmake/version.cmake asks git for the commit that is reported as the build
# id; keep it from picking up a surrounding (recipe) repository.
export GIT_CEILING_DIRECTORIES="$(dirname "${SRC_DIR}")"

emcmake cmake ${CMAKE_ARGS} -S . -B build-lib \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DBUILD_AS_CPP_LIBRARY=ON \
    -DGMP_LIB="${PREFIX}/lib/libgmp.a" \
    -DGMPXX_LIB="${PREFIX}/lib/libgmpxx.a"

make -C build-lib -j"${CPU_COUNT}" cadabra2++_static

# What `make install` does, without the shared library
mkdir -p "${PREFIX}/lib" "${PREFIX}/include/cadabra2++"
cp "$(find build-lib -name 'libcadabra2++_static.a')" "${PREFIX}/lib/"
cp -r build-lib/include "${PREFIX}/include/cadabra2++/"

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
