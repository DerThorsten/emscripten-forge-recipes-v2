# executorch-cpp

## Changes

- **executorch-cpp**: `flatbuffers 25.9.23.*` in build: `flatc` from
  conda-forge was 26, our `flatbuffers-static` is 25.9.23 (the generated
  headers refuse another version). The cmake calls pass `${CMAKE_ARGS}`
  (wasm64).
