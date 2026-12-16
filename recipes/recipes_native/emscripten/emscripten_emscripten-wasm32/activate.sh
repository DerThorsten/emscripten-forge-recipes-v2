if [ -z ${CONDA_FORGE_EMSCRIPTEN_WASM_32_ACTIVATED+x} ]; then

    export CONDA_FORGE_EMSCRIPTEN_WASM_32_ACTIVATED=1
    export MESON_CROSS_FILE="${BUILD_PREFIX}/etc/emscripten.meson.cross"

    # The no-threads flavor: emcc drops these flags when a build system
    # passes them (emscripten-core patch 0008). The threaded flavor
    # (emscripten-mt, activated after this) sets its own list.
    export EM_FORGE_REMOVE_FLAGS="-pthread -sUSE_PTHREADS -sUSE_PTHREADS=1"
    # emcc stops with an error on these: this compiler builds wasm32
    export EM_FORGE_FORBIDDEN_FLAGS="-m64 -sMEMORY64 -sMEMORY64=1 -sMEMORY64=2"
    # (for emcc's messages; emscripten-mt replaces it with its own name)
    export EM_FORGE_COMPILER="emscripten_emscripten-wasm32"
fi

export HOST="wasm32-unknown-emscripten" 