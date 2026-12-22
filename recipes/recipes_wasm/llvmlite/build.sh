#!/bin/bash
set -euxo pipefail

export PYTHONNOUSERSITE=1

# Tell ffi/build.py._is_emscripten_build() that we're cross-compiling for WASM.
# EMSDK is usually set by emscripten-forge CI already, but be explicit.
export EMSCRIPTEN=1

# Statically link LLVM into libllvmlite.so SIDE_MODULE; disable CMake IPO
# (Emscripten does its own LTO at link time via wasm-ld).
export LLVMLITE_SHARED=0
export LLVMLITE_LTO=0

# llvmlite 0.50 officially supports LLVM 22; emscripten-forge 6x ships LLVM 23.
export LLVMLITE_SKIP_LLVM_VERSION_CHECK=1

# CMake needs to find the emscripten-forge LLVM (llvm-static) AND LLD
# (lld-static) cmake configs; lldWasm + lldCommon are used by wasmlinker.cpp.
export CMAKE_ARGS="-DLLVM_DIR=$PREFIX/lib/cmake/llvm \
                   -DLLD_DIR=$PREFIX/lib/cmake/lld"

# Build the C extension (emcmake cmake is invoked by the patched ffi/build.py)
# and install the Python package into $PREFIX.
${PYTHON} setup.py build --force
${PYTHON} setup.py install --prefix="$PREFIX"

# With threads: a module that llvmlite links at run time needs emscripten's
# start-up code for thread-local storage (see wasmengine.py). Emscripten made
# that object when it linked libllvmlite.so above; without threads there is none.
# Both files below are linker inputs at run time. They are not named *.o / *.a:
# tools that pack an environment for the browser (empack configs) drop those,
# and wasm-ld recognizes them by their content.
crt=$(find "$BUILD_PREFIX/opt/emsdk/upstream/emscripten/cache/sysroot/lib" -path "*/pic/crtbegin-mt.o")
binding_dir=$(find "$PREFIX/lib" -type d -path "*/llvmlite/binding")
if [[ -n "$crt" ]]; then
    cp "$crt" "${binding_dir}/crtbegin-mt.wasmobj"
fi

# compiler-rt builtins for those modules (i128 arithmetic: __multi3 ...); the
# main module does not export them (see wasmengine.py). Emscripten made the
# PIC archive when it linked libllvmlite.so (a side module gets it linked in).
builtins=$(find "$BUILD_PREFIX/opt/emsdk/upstream/emscripten/cache/sysroot/lib" -path "*/pic/libclang_rt.builtins*.a" -print -quit)
cp "${builtins}" "${binding_dir}/clang_rt.builtins.wasmlib"

