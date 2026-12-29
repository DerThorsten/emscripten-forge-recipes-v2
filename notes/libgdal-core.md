# libgdal-core

## Changes

- **libgdal-core**: compiled with `-include cstdlib`: gdal calls
  `std::strtoull` and friends without including `<cstdlib>`, which the
  libc++ of emscripten 7 no longer brings in through other headers. C++
  compiler listed in every output; the static build and the test build pass
  `${CMAKE_ARGS}` (wasm64).
- **libgdal-core** (second try): also `-include atomic`
  (`apps/gdalalg_raster_tile.h` uses `std::atomic` without the header).
