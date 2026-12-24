#!/bin/bash
set -euxo pipefail

sysroot_path="${EMSCRIPTEN_FORGE_EMSDK_DIR}/upstream/emscripten/cache/sysroot"

# what clang gets for every cell (kernel.json)
kernel_args="-fwasm-exceptions;-mllvm;-wasm-enable-sjlj"

if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    # Cells are compiled as emcc compiles with -pthread.
    kernel_args="${kernel_args};-pthread;-D__EMSCRIPTEN_SHARED_MEMORY__=1"

    # clang links every cell with emscripten's start-up code for thread-local
    # storage and looks for it at this path (clang recipe, patch
    # wasm-interpreter-threads): into the kernel's file system.
    case "${target_platform}" in
      emscripten-wasm64) crt="lib/wasm64-emscripten/pic/crtbegin-mt.o"; embuilder build crtbegin-mt --pic --wasm64 ;;
      *) crt="lib/wasm32-emscripten/pic/crtbegin-mt.o"; embuilder build crtbegin-mt --pic ;;
    esac

    # Web workers for threads are created before the kernel starts: a cell
    # that starts a thread and joins it does not return to the event loop in
    # between, and a new worker only comes to life there. 4 of them, or as
    # many as whoever loads the kernel asks for with the module option
    # `pthreadPoolSize`. More threads than that at the same time: starting one
    # fails (std::system_error) instead of waiting forever.
    #
    # keep_runtime.js: the kernel must not end when a thread does.
    export LDFLAGS="${LDFLAGS} -sPTHREAD_POOL_SIZE=Module.pthreadPoolSize??4 -sPTHREAD_POOL_SIZE_STRICT=2 --preload-file ${sysroot_path}/${crt}@/${crt} --post-js ${RECIPE_DIR}/keep_runtime.js"
fi

# A cell is linked without compiler-rt (128-bit long double and integers,
# complex numbers; std::this_thread::sleep_for calls __floatditf). The kernel
# has these functions, but hidden: export them, so that cells find them.
builtins=$("${EMSCRIPTEN_FORGE_EMSDK_DIR}/upstream/bin/llvm-nm" --defined-only --extern-only -j \
    "${sysroot_path}/lib/wasm32-emscripten/libclang_rt.builtins.a" 2>/dev/null \
    | grep '^__' | sort -u | sed 's/^/--export-if-defined=/' | paste -sd, -)
export LDFLAGS="${LDFLAGS} -Wl,${builtins}"

emcmake cmake ${CMAKE_ARGS} -S "${SRC_DIR}" -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
  -DCMAKE_PREFIX_PATH="${PREFIX}" \
  -DXEUS_CPP_BUILD_TESTS=OFF \
  -DXEUS_CPP_WASM_KERNEL_EXTRA_ARGS="${kernel_args}" \
  -DSYSROOT_PATH="${sysroot_path}"

ninja -C build -j "${CPU_COUNT:-2}"
ninja -C build install

# With threads: emscripten starts each thread's worker from "its own script",
# by URL, but a kernel is loaded from a blob and does not know its URL. Start
# the workers from the kernel's own source instead, as xeus-python does.
# (Fails if emscripten changes that line.)
if [[ "${EM_FORGE_THREADS:-0}" == "1" ]]; then
    node -e '
const fs = require("fs");
const file = process.argv[1];
const before = "worker=new Worker(pthreadMainJs,{name:\"em-pthread\"})";
const after = "worker=new Worker(globalThis.xeusThreadScript??=URL.createObjectURL(new Blob([\"var _scriptName;var createXeusModule=\"+createXeusModule.toString()+\";createXeusModule();\"],{type:\"text/javascript\"})),{name:\"em-pthread\"})";
const text = fs.readFileSync(file, "utf8");
if (text.split(before).length !== 2) throw new Error("pthreadMainJs not found in the kernel");
fs.writeFileSync(file, text.replace(before, after));
' "${PREFIX}/bin/xcpp.js"
fi
