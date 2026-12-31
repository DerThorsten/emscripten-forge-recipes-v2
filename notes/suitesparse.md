# suitesparse

## Changes

- **suitesparse**: with threads its one program (`suitesparse_mongoose`) is
  linked with `INITIAL_MEMORY` instead of `INITIAL_HEAP` (emcc: "INITIAL_HEAP
  is currently not compatible with IMPORTED_MEMORY").
- **suitesparse**: every library package installs its own license into
  `share/licenses/<package>`, so that packages linked with it can ship it.
