# rapidjson

## Changes

- **rapidjson, eigen, doctest, cpp-expected, cpp-tabulate, eventpp, simde,
  tsl_ordered_map, fxdiv**: header-only, so one build for both ABI flavors (no
  threaded variant, no `emscripten-abi` pin), as xsimd. **eigen, simde,
  fxdiv**: no longer `noarch: generic` (they are in a wasm folder and their
  tests need the emscripten compiler). **rapidjson, doctest, cpp-expected,
  cpp-tabulate, eventpp, tsl_ordered_map**: a test that compiles a small
  program against the headers and runs it in node (was: file checks only or
  generic-testing only). **cpp-expected**: `build.sh` used `make` and built
  the package's test suite, which downloads catch2 and does not compile
  (`std::nothrow`); now `-DEXPECTED_BUILD_TESTS=OFF` with ninja.
  **fxdiv**: C compiler in build (was only `cmake`, so no compiler package),
  `emcmake` and ninja, `${CMAKE_ARGS}` in the test's cmake call. **simde,
  stb**: `${CMAKE_ARGS}` in the test's cmake call (wasm64).
- **rapidjson**: installs its license into `share/licenses/rapidjson`, so
  that packages built with it can ship it.
