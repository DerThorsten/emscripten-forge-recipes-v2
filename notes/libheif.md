# libheif

## Changes

- **libheif, leveldb, sparrow-ipc**: cmake calls (libheif: the build too, the
  others: the test) pass `${CMAKE_ARGS}`; on wasm64 the cmake config files
  claimed 4-byte pointers or were refused.
- **libheif** (`libheif-static`): installs its license into
  `share/licenses/libheif-static`, so that packages linked with it can ship it.
  `zlib-static` may be any 1.x at runtime, as its pin.
