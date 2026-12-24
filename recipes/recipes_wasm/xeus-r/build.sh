#!/bin/bash

set -eux

export CFLAGS="-fPIC"
export CXXFLAGS="-fPIC"
export LDFLAGS="-L$PREFIX/lib"

# threaded flavor: workers that exist before the kernel starts (a new worker
# only comes to life when its creator returns to the event loop; R waiting
# for a thread pool never does). 8 of them, or as many as the module option
# `pthreadPoolSize` asks for; more threads than that fail instead of hanging.
# 8, not 4 as in xeus-python: RcppThread packages use two threads per core
# (rvinecopulib with cores = 4 has 8 at the same time).
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    export LDFLAGS="${LDFLAGS} -sPTHREAD_POOL_SIZE=Module.pthreadPoolSize??8 -sPTHREAD_POOL_SIZE_STRICT=2"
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
    -DBUILD_TESTING=OFF                                    \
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
let text = fs.readFileSync(file, "utf8");
if (text.split(before).length !== 2) throw new Error("pthreadMainJs not found in the kernel");
text = text.replace(before, after);
// The kernel must not end its runtime: emscripten does that after the first
// message of a thread worker it handles (a kernel has no running main()),
// and ends all thread workers with it. Every thread after that failed with
// "Resource temporarily unavailable".
const exits = "var noExitRuntime=false;";
if (text.split(exits).length !== 2) throw new Error("noExitRuntime not found in the kernel");
text = text.replace(exits, "var noExitRuntime=true;");
fs.writeFileSync(file, text);
' $PREFIX/bin/xr.js
fi

cat $PREFIX/share/jupyter/kernels/xr/kernel.json
