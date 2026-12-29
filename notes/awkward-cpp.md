# awkward-cpp

## Changes

- **awkward-cpp**: `build.sh` did not use the recipe's `overwriteProp.cmake`,
  so `_ext.so` was no side module ("need the dylink section to be first");
  `pybind11` from the build environment; the `cmake --version` warm-up.
- **awkward-cpp** (second try): `libawkward.so` is also copied to
  `$PREFIX/lib`: `_ext.so` needs it and the loader looks for needed
  libraries there, not next to the module (404 for `libawkward.so`).
