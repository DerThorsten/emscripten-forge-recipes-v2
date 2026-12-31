# pillow

## Changes

- **pillow**: `jpeg-static` and `zlib-static` do not exist, they are
  `libjpeg-turbo-static` and `libzlib-static`; lcms2 is on; `pybind11` in
  build; tests check every codec and round-trip an image.
- Ships the licenses of the static libraries it is linked with
  (`license_file`).
