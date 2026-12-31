# argparse

## Changes

- **cpp-argparse** (folder `argparse`): header-only, so one build for both
  ABI flavors (no threaded variant, no `emscripten-abi` pin). Built through
  `emcmake cmake ${CMAKE_ARGS}` and ninja (it called plain `cmake`).
- **cpp-argparse** (build 1): installs its license into
  `share/licenses/cpp-argparse`, so that packages built with it can ship it.
