# executorch-cpp

## Changes

- **executorch-cpp**: `flatbuffers 25.9.23.*` in build: `flatc` from
  conda-forge was 26, our `flatbuffers-static` is 25.9.23 (the generated
  headers refuse another version). The cmake calls pass `${CMAKE_ARGS}`
  (wasm64).
- **executorch-cpp** (build 2): installs its license into
  `share/licenses/executorch-cpp-static`, so that packages linked with it can
  ship it.
