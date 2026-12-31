# libtiff

## Changes

- **libtiff**: cmake was called without `${CMAKE_ARGS}` (on wasm64 its config
  files then claimed 4-byte pointers), and `LDFLAGS` was overwritten.
- **libtiff**: installs its license into `share/licenses/libtiff-static`, so
  that packages linked with it can ship it.
