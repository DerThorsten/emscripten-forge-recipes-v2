# suitesparse

## Changes

- **suitesparse**: with threads its one program (`suitesparse_mongoose`) is
  linked with `INITIAL_MEMORY` instead of `INITIAL_HEAP` (emcc: "INITIAL_HEAP
  is currently not compatible with IMPORTED_MEMORY").
