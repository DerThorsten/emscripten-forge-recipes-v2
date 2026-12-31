# reference counts that several threads may change, in the threaded flavor
THREAD_SAFE=OFF
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    THREAD_SAFE=ON
fi

# Create build directory
mkdir -p build
cd build

emcmake cmake ${CMAKE_ARGS} \
    -DCMAKE_CXX_STANDARD=17 \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_TESTS=OFF \
    -DBUILD_BENCHMARKS=OFF \
    -DINTEGER_CLASS=boostmp \
    -DWITH_BOOST=ON \
    -DBoost_INCLUDE_DIR=$PREFIX/include \
    -DBUILD_SHARED_LIBS=ON \
    -DCMAKE_PREFIX_PATH=$PREFIX \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DBUILD_FOR_DISTRIBUTION=yes \
    -DWITH_SYMENGINE_THREAD_SAFE=$THREAD_SAFE \
    -DWITH_SYMENGINE_RCP=ON \
    -DWITH_FLINT=OFF \
    -DWITH_PIRANHA=OFF \
    -DWITH_GMP=OFF \
    -DWITH_MPFR=OFF \
    -DWITH_MPC=OFF \
    -DWITH_OPENMP=OFF \
    ..

emmake make install -j8

# the licenses of the libraries it is built with, for the outputs
# (recipe.yaml): they are not installed any more when an output is packaged
cp -r $PREFIX/share/licenses $SRC_DIR/library-licenses

# the license, for the packages the headers are compiled into
mkdir -p $PREFIX/share/licenses/symengine-dev
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/symengine-dev/
