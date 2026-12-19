#!/bin/bash

set -eux

export CFLAGS="-fPIC"
export CXXFLAGS="-fPIC"
export LDFLAGS="-L$PREFIX/lib"

# Install r-hera
$R CMD INSTALL $R_ARGS hera

# threaded flavor: workers that exist before the kernel starts (a new worker
# only comes to life when its creator returns to the event loop; R waiting
# for a thread pool never does). 4 of them, or as many as the module option
# `pthreadPoolSize` asks for; more threads than that fail instead of hanging.
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    export LDFLAGS="${LDFLAGS} -sPTHREAD_POOL_SIZE=Module.pthreadPoolSize??4 -sPTHREAD_POOL_SIZE_STRICT=2"
fi

# Create build directory
mkdir -p build
cd build

# Set up the environment variables for cross-compiling to WASM
export CMAKE_PREFIX_PATH=$PREFIX
export CMAKE_SYSTEM_PREFIX_PATH=$PREFIX

# Configure step with Emscripten's emcmake
emcmake cmake ${CMAKE_ARGS} -S .. -B .                     \
    -DXEUS_R_LINK_LIBPYTHON=OFF                            \
    -DCMAKE_BUILD_TYPE=Release                             \
    -DCMAKE_PREFIX_PATH=$PREFIX                            \
    -DCMAKE_INSTALL_PREFIX=$PREFIX                         \
    -DXEUS_R_EMSCRIPTEN_WASM_BUILD=ON                      \
    -DCMAKE_VERBOSE_MAKEFILE=ON

# Build step with emmake
emmake make -j1

# Install step
emmake make install

# threaded flavor: emscripten starts each thread's worker from "its own
# script", by URL. A kernel is loaded by a loader (jupyterlite-xeus,
# xeus-runner) with importScripts, eval or from a blob, so it does not know
# its URL. Start the workers from the kernel's own source instead, as
# xeus-python does. (Fails if emscripten changes that line.)
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    node -e '
const fs = require("fs");
const file = process.argv[1];
const before = "worker=new Worker(pthreadMainJs,{name:\"em-pthread\"})";
const after = "worker=new Worker(globalThis.xeusThreadScript??=URL.createObjectURL(new Blob([\"var _scriptName;var createXeusModule=\"+createXeusModule.toString()+\";createXeusModule();\"],{type:\"text/javascript\"})),{name:\"em-pthread\"})";
const text = fs.readFileSync(file, "utf8");
if (text.split(before).length !== 2) throw new Error("pthreadMainJs not found in the kernel");
fs.writeFileSync(file, text.replace(before, after));
' $PREFIX/bin/xr.js
fi

cat $PREFIX/share/jupyter/kernels/xr/kernel.json
