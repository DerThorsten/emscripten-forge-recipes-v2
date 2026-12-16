# The threaded flavor: the same compiler, plus -pthread for compiling and linking.
# Runs after the activation of emscripten-core (file name sorts last), which
# sets EMCC_CFLAGS; emcc adds EMCC_CFLAGS to every call.
# Recipes that need to know test `EM_FORGE_THREADS` (unset in the normal flavor).
if [ -z ${EM_FORGE_THREADS+x} ]; then
    export EM_FORGE_THREADS=1
    export EMCC_CFLAGS="${EMCC_CFLAGS} -pthread"
    # replaces the list of the no-threads compiler: here it is "threads off"
    # that must not be passed
    export EM_FORGE_REMOVE_FLAGS="-sUSE_PTHREADS=0"
    # the name of this package: the compiler's name with emscripten-mt in front
    # (EM_FORGE_FORBIDDEN_FLAGS of the compiler stays: wasm32 / wasm64)
    export EM_FORGE_COMPILER="emscripten-mt_${EM_FORGE_COMPILER#emscripten_}"
fi
