# openexr

## Changes

- **openexr** (`openexr-static`) 3.4.18 -> 3.4.19 from the old repo (9357,
  `emforge port update`): version and checksum only. Threading stays off
  (`OPENEXR_ENABLE_THREADING=OFF`) in both flavors. Nothing depends on it.
  3.5.5 (version update, 2026-12-26): the three patches are redone against
  3.5.5 with the same effect. `disable-openjph` is now one line (the branch
  with the vendored OpenJPH is `elseif (NOT EMSCRIPTEN)`), `disable-htj2k`
  also covers the new `EXR_COMPRESSION_LJ2K` case (it shares the HT code),
  `disable-sse-wasm` follows the changed condition. New in 3.5 and built:
  the vendored zstd (`EXR_COMPRESSION_ZSTD`).
  Build 1: `zstd-static` instead of the vendored zstd (as the old repo).
  `OPENEXR_ENABLE_THREADING` follows the flavor. New test: files with zip,
  piz and zstd compression, with threads also through openexr's thread pool.
- **openexr**: installs its license into `share/licenses/openexr-static`, so
  that packages linked with it can ship it. Its zlib and libdeflate pins are
  as wide as those in `variant.yaml`.
