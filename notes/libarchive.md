# libarchive

## Changes

- **libarchive** (`libarchive-static`): installs its license into
  `share/licenses/libarchive-static`, so that packages linked with it can ship
  it. `zlib-static` and `libbzip2-static` may be any 1.x at runtime, as their
  pins.
