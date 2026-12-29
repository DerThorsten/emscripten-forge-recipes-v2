# argparse

## Changes

- **cpp-argparse** (folder `argparse`): header-only, so one build for both
  ABI flavors (no threaded variant, no `emscripten-abi` pin). Built through
  `emcmake cmake ${CMAKE_ARGS}` and ninja (it called plain `cmake`).
