export CFLAGS="${CFLAGS} -I${PREFIX}/include"
export CXXFLAGS="${CXXFLAGS} -I${PREFIX}/include"

mkdir build
cd build
mkdir -p $PREFIX

# Configure step
# CMAKE_C_FLAGS is passed again: on wasm64 CMAKE_ARGS sets it (to -m64), and
# cmake then no longer reads CFLAGS (gmp.h was not found)
cmake ${CMAKE_ARGS} ..                    \
    -GNinja                               \
    -DCMAKE_C_FLAGS="${CFLAGS}"           \
    -DCMAKE_CXX_FLAGS="${CXXFLAGS}"       \
    -DCMAKE_PREFIX_PATH:PATH=${PREFIX}    \
    -DCMAKE_INSTALL_PREFIX:PATH=${PREFIX} \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON  \
    -DCMAKE_BUILD_TYPE=Release            \
    -DSHARED=OFF                          \
    -DTESTS=OFF

ninja install

# Copy wasm files also
cp *.wasm $PREFIX/bin/

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
