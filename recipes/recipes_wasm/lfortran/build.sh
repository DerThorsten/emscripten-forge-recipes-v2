set -e
set -x

mkdir -p src/bin/asset_dir
cp -v $BUILD_PREFIX/share/lfortran/lib/*.mod src/bin/asset_dir

# CMAKE_ARGS gives an unversioned liblfortran_runtime.so (no soname symlinks)
emcmake cmake ${CMAKE_ARGS} \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_FLAGS_DEBUG="-Wall -Wextra -fexceptions" \
    -DCMAKE_CXX_FLAGS_RELEASE="-Wall -Wextra -fexceptions" \
    -DWITH_LLVM=no \
    -DLFORTRAN_BUILD_ALL=no \
    -DLFORTRAN_BUILD_TO_WASM=yes \
    -DWITH_STACKTRACE=no \
    -DCMAKE_PREFIX_PATH="$CMAKE_PREFIX_PATH_LFORTRAN;$CONDA_PREFIX" \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    .

# Build step
emmake make -j${CPU_COUNT:-8}

# Install step
emmake make install

cp src/lfortran/tests/test_lfortran.js $PREFIX/bin/test_lfortran.js
cp src/lfortran/tests/test_lfortran.wasm $PREFIX/bin/test_lfortran.wasm

# The licenses of the static libraries, for the output lfortran (see recipe.yaml)
cp -r $PREFIX/share/licenses $SRC_DIR/library-licenses

# (no PKG_NAME in a staging build)
mkdir -p $PREFIX/share/licenses/lfortran-static
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/lfortran-static/
