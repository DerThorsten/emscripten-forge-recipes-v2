#!/bin/bash
set -e

# wasm64: -m64 for every emcc call, also the ones that build the ports;
# embuilder has a flag of its own
EMBUILDER_ARCH=""
if [ "$target_platform" == "emscripten-wasm64" ]; then
    export EMCC_CFLAGS="${EMCC_CFLAGS} -m64"
    EMBUILDER_ARCH="--wasm64"
fi

# SDL2 and SDL2_image / _mixer / _ttf from emscripten's ports, as position
# independent code and with wasm longjmp: the same set (and formats) as
# pygame-ce's own Pyodide build (pyproject.toml [tool.cibuildwheel.pyodide])
# and Pyodide's recipe.
touch dummy.c
PORT_FLAGS="-sSUPPORT_LONGJMP=wasm -sSIDE_MODULE=1 -fPIC"
emcc dummy.c -o dummy.so ${PORT_FLAGS} "--use-port=sdl2_image:formats=bmp,gif,jpg,lbm,pcx,png,pnm,qoi,svg,tga,xcf,xpm,xv"
emcc dummy.c -o dummy.so ${PORT_FLAGS} -sUSE_FREETYPE=1
# through emcc, not embuilder: emcc builds the variant that goes with the
# compiler flags (threads flavor: "-mt"), embuilder only the plain one
# (the ports they need first: emcc cannot build a port from within the build
# of another one, "attempt to lock the cache while a parent process is
# holding the lock")
embuilder --pic ${EMBUILDER_ARCH} build libhtml5 freetype harfbuzz ogg vorbis mpg123 libmodplug
emcc dummy.c -o dummy.so ${PORT_FLAGS} --use-port=sdl2
emcc dummy.c -o dummy.so ${PORT_FLAGS} --use-port=sdl2_ttf
emcc dummy.c -o dummy.so ${PORT_FLAGS} "--use-port=sdl2_mixer:formats=ogg,mp3,mod,mid"

# wasm64: wasm-opt fails on a memory64 side module with SDL2's EM_ASM data
# ("Segment data not found between symbols __start_em_lib_deps ..."). Without
# -O2 in EMCC_CFLAGS the link does not run it; the sources are still compiled
# optimized (meson's release build type)
if [ "$target_platform" == "emscripten-wasm64" ]; then
    export EMCC_CFLAGS="${EMCC_CFLAGS/-O2/}"
fi

# emscripten 7 names the SDL2_image port built with wasm longjmp
# "...-legacysjlj" (as libpng and freetype), no longer "...-wasm-sjlj"
sed -i.bak 's/-xv-wasm-sjlj/-xv-legacysjlj/' meson.build
grep -q -- '-xv-legacysjlj' meson.build

# threads flavor: the ports are named "...-mt..."; meson.build has the plain names
PIC_DIR="$(em-config CACHE)/sysroot/lib/${target_platform#emscripten-}-emscripten/pic"
ls "${PIC_DIR}"
for lib in "${PIC_DIR}"/lib*-mt*.a; do
    [ -e "${lib}" ] || continue
    mt=$(basename "${lib}" .a)
    mt=${mt#lib}
    sed -i.bak "s/'-l${mt/-mt/}'/'-l${mt}'/" meson.build
done

${PYTHON} -m pip install . -vv --no-deps --no-build-isolation \
    -Csetup-args="--cross-file=${MESON_CROSS_PYTHON_FILE}" \
    -Csetup-args="-Demscripten_type=pyodide"
