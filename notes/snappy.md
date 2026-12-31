# snappy

## Changes

- **snappy**: the cmake call of the test (`build_tests.sh`) passes
  `${CMAKE_ARGS}`; without it the wasm64 test did not find Snappy, so
  `snappy-static` had no wasm64 package and arrow could not be built there.
- **snappy**: installs its license into `share/licenses/snappy-static`, so
  that packages linked with it can ship it.
