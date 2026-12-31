echo "Building GMP"

# the workflow in the gmp makefile is to
# first compile some "generator" programs
# and then run them to generate some source files.
# Since these "generator" programs are binaries,
# they will be wasm / js binaries when compiling
# with emscripten. Therefore, we need to run them
# with node instead of executing them directly.
# (no `sed -i`: it differs between linux and macOS)
sed 's#\./gen-#node ./gen-#g' Makefile.in > Makefile.in.new
mv Makefile.in.new Makefile.in

CC_FOR_BUILD=emcc CPP_FOR_BUILD=emcc HOST_CC=emcc  emconfigure ./configure \
    CFLAGS="$CFLAGS -fPIC" \
    --prefix=${PREFIX}  \
    --disable-assembly  \
    --enable-cxx \
    --host=none

emmake make -j${CPU_COUNT}
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYING.LESSERv3" "$PREFIX/share/licenses/$PKG_NAME/"
