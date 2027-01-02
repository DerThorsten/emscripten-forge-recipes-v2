# libgdal-core

## Changes

- **libgdal-core**: compiled with `-include cstdlib`: gdal calls
  `std::strtoull` and friends without including `<cstdlib>`, which the
  libc++ of emscripten 7 no longer brings in through other headers. C++
  compiler listed in every output; the static build and the test build pass
  `${CMAKE_ARGS}` (wasm64).
- **libgdal-core** (second try): also `-include atomic`
  (`apps/gdalalg_raster_tile.h` uses `std::atomic` without the header).
- **libgdal-core**: `libgdal-core-static` installs its license into
  `share/licenses/libgdal-core-static`, so that packages linked with it can
  ship it. `libgdal-core` ships the licenses of the static libraries it is
  linked with (`license_file`). The upper bounds of the static libraries at
  runtime keep as many version parts as their pins.
- License of `libgdal-core`: also LGPL-2.1-or-later, of `libiconv-static`,
  which is linked in.
