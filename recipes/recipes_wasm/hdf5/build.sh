mkdir build
cd build

# thread safe only in the threaded flavor (compiler emscripten-mt). HDF5
# calls thread safety together with the high-level library "unsupported"
# (the HL library itself is not thread safe); conda-forge builds it the same way.
THREADSAFE=OFF
if [ "${EM_FORGE_THREADS:-0}" = "1" ]; then
    THREADSAFE=ON
fi

emcmake cmake .. ${CMAKE_ARGS} \
    -DCMAKE_INSTALL_PREFIX=${PREFIX} \
    -DH5_HAVE_GETPWUID=OFF \
    -DH5_HAVE_SIGNAL=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON \
    -DBUILD_STATIC_LIBS=OFF \
    -DONLY_SHARED_LIBS=ON \
    -DBUILD_TESTING=OFF \
    -DCMAKE_C_FLAGS="${CFLAGS} -fPIC -Wno-incompatible-pointer-types-discards-qualifiers" \
    -DCMAKE_SHARED_LINKER_FLAGS="${LDFLAGS}" \
    -DHDF5_BUILD_EXAMPLES=OFF \
    -DHDF5_BUILD_TOOLS=OFF \
    -DHDF5_BUILD_UTILS=OFF \
    -DHDF5_BUILD_HL_LIB=ON \
    -DHDF5_ENABLE_THREADSAFE=${THREADSAFE} \
    -DALLOW_UNSUPPORTED=ON \
    -DHDF5_ENABLE_Z_LIB_SUPPORT=ON \
    -DHDF5_ENABLE_SZIP_SUPPORT=OFF \
    -DHDF5_ENABLE_ROS3_VFD=OFF \
    -DZLIB_INCLUDE_DIR=${PREFIX}/include \
    -DZLIB_LIBRARY=${PREFIX}/lib/libz.a

emmake make -j ${CPU_COUNT}
emmake make install
