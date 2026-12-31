#!/bin/bash
set -ex

# Specific variables for cross-compilation
if [[ "$target_platform" == "emscripten-wasm32" ]]; then
    USE_WASM64=FALSE
    M64_FLAGS=""
elif [[ "$target_platform" == "emscripten-wasm64" ]]; then
    # -m64 must be in CMAKE_C_FLAGS on the command line (Emscripten.cmake decides
    # 32 / 64 bit from it) and in EMCC_CFLAGS (every emcc call, e.g. the ports)
    USE_WASM64=TRUE
    M64_FLAGS="-m64"
    export EMCC_CFLAGS="${EMCC_CFLAGS} -m64"
else
    echo "Unsupported target_platform: $target_platform"
    exit 1
fi

# threaded flavor: workers that exist before python starts. A thread started
# from python is waited for at once, and a new worker only comes to life when
# its creator returns to the browser's event loop. 4 of them, or as many as
# whoever creates the runtime asks for with the module option
# `pthreadPoolSize` (pyjs: `initialize({moduleOptions: {pthreadPoolSize: 16}})`).
# More threads than that at the same time: starting one fails ("can't start
# new thread") instead of waiting forever (PTHREAD_POOL_SIZE_STRICT=2).
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    export LDFLAGS="${LDFLAGS} -sPTHREAD_POOL_SIZE=Module.pthreadPoolSize??4 -sPTHREAD_POOL_SIZE_STRICT=2"
fi

# detect python version (e.g. 3.14)
PY_VER=$(basename "$PREFIX"/include/python3.* | sed 's/^python//')
echo "Detected Python version:" $PY_VER

# libpyjs + the runtime (pyjs_runtime_browser.{js,wasm}) + the python module,
# all installed into $PREFIX (the host env, which is also where the static
# libraries are linked from). Needs esbuild on PATH (src/js -> libpyjs) and
# nanobind in the host env's site-packages.
# (The JavaScript of the npm package is the output pyjs-npm, see recipe.yaml.)
emcmake cmake ${CMAKE_ARGS} -S . -B _build_conda \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_PREFIX_PATH=$PREFIX \
    -DCMAKE_FIND_ROOT_PATH=$PREFIX \
    -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=ON \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_C_FLAGS="${M64_FLAGS}" \
    -DCMAKE_CXX_FLAGS="${M64_FLAGS}" \
    -DWASM64=$USE_WASM64 \
    -DPY_VERSION=$PY_VER

# (`cmake` is wrapped by emcmake in the build env, which breaks `cmake --build`)
cd _build_conda
emmake make -j${CPU_COUNT:-4}
emmake make install

# the runtime as an ES module too, as in the npm package (npm/build.mjs does
# the same): the JavaScript of pyjs-npm imports pyjs_runtime_browser.mjs
RUNTIME=$PREFIX/lib_js/pyjs/pyjs_runtime_browser
cp $RUNTIME.js $RUNTIME.mjs
printf '\nexport default createModule;\n' >> $RUNTIME.mjs

# threaded flavor: emscripten starts each thread's worker from "its own
# script", which it cannot know inside an ES module. Start the workers from
# this module, as modules. (Fails if emscripten changes that line.)
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    node -e '
const fs = require("fs");
const file = process.argv[1];
const before = "worker=new Worker(pthreadMainJs,{name:\"em-pthread\"})";
const after = "worker=new Worker(import.meta.url,{type:\"module\",name:\"em-pthread\"})";
const text = fs.readFileSync(file, "utf8");
if (text.split(before).length !== 2) throw new Error("pthreadMainJs not found in the runtime");
fs.writeFileSync(file, text.replace(before, after));
' $RUNTIME.mjs
fi

# the licenses of the static libraries, for the outputs: they do not see the
# host environment of this script, only the work folder and the new files
cp -r $PREFIX/share/licenses $SRC_DIR/library-licenses

mkdir -p $PREFIX/share/licenses/libpyjs-static
cp $SRC_DIR/LICENSE $PREFIX/share/licenses/libpyjs-static/
