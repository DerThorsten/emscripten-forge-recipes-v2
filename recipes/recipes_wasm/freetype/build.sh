mkdir build && cd build

export CFLAGS="${CFLAGS} -fwasm-exceptions"
export LDFLAGS="${LDFLAGS} -fwasm-exceptions"
export CXXFLAGS="${CXXFLAGS} -fwasm-exceptions"

# if pkg name is freetype, build shared,
# if its freetype-static build static
if [ "$PKG_NAME" = "freetype" ]; then
    BUILD_SHARED_LIBS=ON
    BUILD_STATIC_LIBS=OFF
elif [ "$PKG_NAME" = "freetype-static" ]; then
    BUILD_SHARED_LIBS=OFF
    BUILD_STATIC_LIBS=ON
else
    echo "Unknown package name: $PKG_NAME"
    exit 1
fi

# (no -matomics here: whether the code uses threads is decided by the
# compiler flavor, and each flavor of cairo etc. gets its flavor of freetype)
emcmake cmake .. ${CMAKE_ARGS} \
    -DCMAKE_INSTALL_PREFIX=${PREFIX} \
    -DFT_DYNAMIC_HARFBUZZ=OFF \
    -DCMAKE_C_FLAGS="${CFLAGS}" \
    -DCMAKE_CXX_FLAGS="${CXXFLAGS}" \
    -DBUILD_SHARED_LIBS=${BUILD_SHARED_LIBS} \
    -DBUILD_STATIC_LIBS=${BUILD_STATIC_LIBS} \
    -DCMAKE_EXE_LINKER_FLAGS="-fwasm-exceptions"

make install -j${CPU_COUNT}

if [ "$PKG_NAME" = "freetype-static" ]; then
    mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
    cp "${SRC_DIR}/docs/GPLv2.TXT" "${SRC_DIR}/docs/FTL.TXT" "${PREFIX}/share/licenses/${PKG_NAME}/"
fi
