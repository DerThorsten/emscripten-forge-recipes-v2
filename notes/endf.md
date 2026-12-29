# endf

## Changes

- **endf**: `cross-python_${{ target_platform }}` (was `_emscripten-wasm32`),
  C compiler, `python` and `pip` in build, `python` in host ("Version
  mismatch: host=3.14, build=3.15"); `build.sh` no longer turns threads off
  (`-s USE_PTHREADS=0`).
