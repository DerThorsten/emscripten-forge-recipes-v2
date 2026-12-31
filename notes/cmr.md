# cmr

## Changes

- **cmr, jxrlib, jasper, libgit2, git2cpp, proxsuite** (wasm64 only): on
  wasm64 `CMAKE_ARGS` has `-DCMAKE_C_FLAGS=-m64`. A cmake call with
  `${CMAKE_ARGS}` therefore no longer reads `CFLAGS` there (cmr: `gmp.h` not
  found; jxrlib: `-Wno-error=incompatible-pointer-types` lost), and a later
  `-DCMAKE_C_FLAGS=...` of the recipe removes the `-m64` that tells cmake
  the pointer size (libgit2: `libgit2ConfigVersion.cmake` checked for 4-byte
  pointers). These recipes pass `-DCMAKE_C_FLAGS="${CFLAGS} ..."` after
  `${CMAKE_ARGS}` (`CFLAGS` has `-m64` on wasm64). jasper, proxsuite
  (tests) and git2cpp: the cmake call passes `${CMAKE_ARGS}`.
- **cmr** (build 1): installs its license into `share/licenses/cmr-static`, so
  that packages linked with it can ship it.
