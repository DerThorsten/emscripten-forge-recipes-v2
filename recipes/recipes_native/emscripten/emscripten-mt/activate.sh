# The threaded flavor: the same compiler, plus -pthread for compiling and linking.
# Runs after the activation of emscripten-core (file name sorts last), which
# sets EMCC_CFLAGS; emcc adds EMCC_CFLAGS to every call.
# Recipes that need to know test `EM_FORGE_THREADS` (unset in the normal flavor).
if [ -z ${EM_FORGE_THREADS+x} ]; then
    export EM_FORGE_THREADS=1
    export EMCC_CFLAGS="${EMCC_CFLAGS} -pthread"
fi
