# libtiff

## Changes

- **libtiff**: cmake was called without `${CMAKE_ARGS}` (on wasm64 its config
  files then claimed 4-byte pointers), and `LDFLAGS` was overwritten.
