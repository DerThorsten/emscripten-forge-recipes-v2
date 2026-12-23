if [ -z ${CONDA_FORGE_EMSCRIPTEN_WASM_64_ACTIVATED+x} ]; then



    export CONDA_FORGE_EMSCRIPTEN_WASM_64_ACTIVATED=1
    export MESON_CROSS_FILE="${BUILD_PREFIX}/etc/emscripten.meson.cross"

    # The no-threads flavor: emcc drops these flags when a build system
    # passes them (emscripten-core patch 0008). The threaded flavor
    # (emscripten-mt, activated after this) sets its own list.
    export EM_FORGE_REMOVE_FLAGS="-pthread -sUSE_PTHREADS -sUSE_PTHREADS=1"
    # emcc stops with an error on these: this compiler builds wasm64
    export EM_FORGE_FORBIDDEN_FLAGS="-m32 -sMEMORY64=0"
    # (for emcc's messages; emscripten-mt replaces it with its own name)
    export EM_FORGE_COMPILER="emscripten_emscripten-wasm64"

    # these flags are passed to emcc, so every package built with emcc gets them
    export EMCC_CFLAGS="${EMCC_CFLAGS} -m64"
    export HOST="wasm64-unknown-emscripten" 
    export CFLAGS="${CFLAGS} -m64"
    export CXXFLAGS="${CXXFLAGS} -m64"
    export LDFLAGS="${LDFLAGS} -m64"
    # cmake: the toolchain file sees the -m64 in EMCC_CFLAGS (emscripten-core
    # patch 0016), so CFLAGS and a recipe's own CMAKE_C_FLAGS work as on wasm32
fi
