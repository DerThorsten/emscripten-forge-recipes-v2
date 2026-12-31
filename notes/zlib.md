# zlib

## Upstream

- [ ] **zlib** (1.4): `find_package(ZLIB CONFIG)` without components fails
  when only the shared or only the static library is installed. Our patch:
  `zlib/patches/0001`.

## Changes

- **zlib**: removed the block that renamed `libz.so.1.3.2` to `libz.so` and
  patched the cmake files with sed. With emscripten 7 cmake installs the
  unversioned library by itself (`CMAKE_PLATFORM_NO_VERSIONED_SONAME` from the
  compiler package), and the block failed because there was nothing to rename.
  The backup file of the remaining sed is no longer packaged.
  1.4: that sed is gone, patch `0001-cmake-config-with-one-library` instead.
  The cmake config of 1.4 wants both libraries when `find_package(ZLIB
  CONFIG)` names no component; we ship them in two packages, so either one is
  enough now. The source comes from the GitHub release (same file, same
  checksum): one of four CI jobs got something else from zlib.net.
- **zlib, zstd, openssl3** (tests): the cmake call of the test passes
  `${CMAKE_ARGS}`. Without it cmake assumed 32 bit pointers on wasm64 and
  refused zlib's own cmake config.
- **zlib**: `libzlib-static` installs its license into
  `share/licenses/libzlib-static`, so that packages linked with it can ship it.
