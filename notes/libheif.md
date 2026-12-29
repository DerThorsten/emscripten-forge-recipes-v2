# libheif

## Changes

- **libheif, leveldb, sparrow-ipc**: cmake calls (libheif: the build too, the
  others: the test) pass `${CMAKE_ARGS}`; on wasm64 the cmake config files
  claimed 4-byte pointers or were refused.
