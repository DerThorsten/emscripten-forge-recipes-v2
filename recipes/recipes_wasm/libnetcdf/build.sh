export CPPFLAGS="${CPPFLAGS} -I${PREFIX}/include"
export LDFLAGS="${LDFLAGS} -L${PREFIX}/lib"

mkdir -p build
cd build

emconfigure ../configure \
    --host=none \
    --disable-parallel4 \
    --disable-dap \
    --disable-dap-remote-tests \
    --disable-nczarr \
    --prefix=$PREFIX

emmake make
emmake make install

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/COPYRIGHT" "$PREFIX/share/licenses/$PKG_NAME/"
