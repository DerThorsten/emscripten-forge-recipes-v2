#!/bin/bash

set -ex

cd build/meson

# multi-threaded compression only in the threaded flavor (compiler emscripten-mt)
MULTI_THREAD=disabled
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
  MULTI_THREAD=enabled
fi

meson setup \
  -Dbin_programs=true \
  -Dbin_contrib=true \
  -Dmulti_thread=$MULTI_THREAD \
  -Dzlib=disabled \
  -Dlzma=disabled \
  -Dlz4=disabled \
  -Ddefault_library=static \
  --prefix=$PREFIX \
  --wrap-mode=nofallback \
  --cross-file=$MESON_CROSS_FILE \
  builddir

cd builddir
ninja
ninja install

# Fix symbolic links
cd $PREFIX/bin
rm unzstd zstdcat
ln -s ./zstd.js unzstd
ln -s ./zstd.js zstdcat
ln -s ./zstd.js zstd

# Install CMake config file with version substitution
mkdir -p ${PREFIX}/lib/cmake/zstd
sed "s/@VERSION@/${PKG_VERSION}/g" ${RECIPE_DIR}/zstdConfig.cmake > ${PREFIX}/lib/cmake/zstd/zstdConfig.cmake

# the license, for the packages this library is linked into
mkdir -p ${PREFIX}/share/licenses/${PKG_NAME}
cp ${SRC_DIR}/LICENSE ${PREFIX}/share/licenses/${PKG_NAME}/
