#!/bin/bash
set -eux

# detect python version (e.g. 3.14)
PY_VER=$(basename "$PREFIX"/include/python3.* | sed 's/^python//')

if [[ "$target_platform" == "emscripten-wasm64" ]]; then
    SIZEOF_VOID_P=8
else
    SIZEOF_VOID_P=4
fi

# What a python main module links: the static libraries python is built
# against in this channel (the same list as in the pyjs runtime). sqlite,
# openssl and lzma are not in it: their extension modules are packages of
# their own (python-sqlite3, python-ssl, python-lzma).
STATIC=$PREFIX/lib/python${PY_VER}/static
PYTHON_LIBRARIES="$PREFIX/lib/libbz2.a;\
$PREFIX/lib/libz.a;\
$PREFIX/lib/libffi.a;\
$PREFIX/lib/libzstd.a;\
$PREFIX/lib/libpython${PY_VER}.a;\
$PREFIX/lib/libexpat.a;\
$PREFIX/lib/libmpdec.a;\
$STATIC/libHacl_Hash_BLAKE2.a;\
$STATIC/libHacl_Hash_MD5.a;\
$STATIC/libHacl_Hash_SHA1.a;\
$STATIC/libHacl_Hash_SHA2.a;\
$STATIC/libHacl_Hash_SHA3.a"

# threaded flavor: workers that exist before python starts (a new worker
# only comes to life when its creator returns to the event loop). 4 of them,
# or as many as whoever loads the kernel asks for with the module option
# `pthreadPoolSize`. More threads than that at the same time: starting one
# fails ("can't start new thread") instead of waiting forever.
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    export LDFLAGS="${LDFLAGS} -sPTHREAD_POOL_SIZE=Module.pthreadPoolSize??4 -sPTHREAD_POOL_SIZE_STRICT=2"
fi

mkdir build
cd build

emcmake cmake ${CMAKE_ARGS} .. \
    -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_PREFIX_PATH=$PREFIX \
    -DCMAKE_INSTALL_PREFIX=$PREFIX \
    -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=ON \
    -DXPYT_EMSCRIPTEN_WASM_BUILD=ON \
    -Dpybind11_DIR=$BUILD_PREFIX/share/cmake/pybind11 \
    -DPYBIND11_PYTHONLIBS_OVERWRITE=OFF \
    -DPYTHON_SIZEOF_VOID_P=$SIZEOF_VOID_P \
    -DPYTHON_INCLUDE_DIR=$PREFIX/include/python$PY_VER \
    -DPYTHON_LIBRARIES="$PYTHON_LIBRARIES"

ninja install

# threaded flavor: emscripten starts each thread's worker from "its own
# script", by URL. A kernel is loaded by a loader (jupyterlite-xeus,
# xeus-runner) with importScripts, eval or from a blob, so it does not know
# its URL. Start the workers from the kernel's own source instead: then no
# loader has to know about threads. (Fails if emscripten changes that line.)
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    node -e '
const fs = require("fs");
const file = process.argv[1];
const before = "worker=new Worker(pthreadMainJs,{name:\"em-pthread\"})";
const after = "worker=new Worker(globalThis.xeusThreadScript??=URL.createObjectURL(new Blob([\"var _scriptName;var createXeusModule=\"+createXeusModule.toString()+\";createXeusModule();\"],{type:\"text/javascript\"})),{name:\"em-pthread\"})";
const text = fs.readFileSync(file, "utf8");
if (text.split(before).length !== 2) throw new Error("pthreadMainJs not found in the kernel");
fs.writeFileSync(file, text.replace(before, after));
' $PREFIX/bin/xpython.js
fi

# remove raw-kernel
rm -rf $PREFIX/share/jupyter/kernels/xpython-raw/
