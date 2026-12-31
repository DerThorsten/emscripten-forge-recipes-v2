# hdf5

## Changes

- **hdf5**: thread safety follows the flavor (`ALLOW_UNSUPPORTED`, as
  conda-forge); the system zlib instead of emscripten's port
  (`-sUSE_ZLIB=1` removed); SZIP off on purpose; program link flags and the
  unused `settings/` folder removed.
- **hdf5**: ships the licenses of the static libraries it is linked with
  (`license_file`).
