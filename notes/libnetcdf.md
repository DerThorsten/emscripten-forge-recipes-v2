# libnetcdf

## Changes

- **libnetcdf** (`libnetcdf-static`): installs its license into
  `share/licenses/libnetcdf-static`, so that packages linked with it can ship
  it. `zlib-static` may be any 1.x at runtime, as its pin.
