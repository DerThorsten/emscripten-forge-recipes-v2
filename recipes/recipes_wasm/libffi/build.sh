#!/bin/bash

#this build script is adapted from the libffi repo at `testsuite/emscripten/build.sh`
set -e

# GET THE TARGET_PLATFORM from the environment variable TARGET_PLATFORM
if [ -z "$target_platform" ]; then
    echo "target_platform is not set. Please set it to the target platform (e.g, wasm32-unknown-emscripten)."
    exit 1
fi

# Common compiler flags
export CFLAGS="-O3 -fPIC 	-fwasm-exceptions -sSUPPORT_LONGJMP"
export CXXFLAGS="$CFLAGS"

export LDFLAGS="-O3  -fwasm-exceptions -sSUPPORT_LONGJMP"

# Specific variables for cross-compilation
if [[ "$target_platform" == "emscripten-wasm32" ]]; then
    export CHOST="wasm32-unknown-linux" # wasm32-unknown-emscripten
elif [[ "$target_platform" == "emscripten-wasm64" ]]; then
    export CHOST="wasm64-unknown-linux" # wasm64-unknown-emscripten
else
    echo "Unsupported target_platform: $target_platform"
    exit 1
fi


# (the prefix itself, not a staging folder: libffi.pc has the paths in it, and
# the prefix in a text file is replaced when the package is installed)
autoreconf -fiv
emconfigure ./configure --host=$CHOST --prefix="$PREFIX" --enable-static --disable-shared --disable-dependency-tracking \
  --disable-builddir --disable-multi-os-directory --disable-raw-api --disable-docs
make install
cp fficonfig.h include/ffi_common.h "$PREFIX/include/"

mkdir -p "$PREFIX/share/licenses/$PKG_NAME"
cp "$SRC_DIR/LICENSE" "$PREFIX/share/licenses/$PKG_NAME/"
