# openjpeg

## Changes

- **openjpeg**, **lcms2**, **libwebp**: thread support follows the flavor
  (was hard-coded off); built through `emcmake cmake ${CMAKE_ARGS}` /
  `--host=$HOST`; only the library is built, so the tiff, png, jpeg and
  zlib dependencies of their command-line tools are gone.
- Installs its license into `share/licenses/openjpeg-static` so that packages
  linked with it can ship it.
