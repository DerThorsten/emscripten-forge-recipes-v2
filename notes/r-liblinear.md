# r-liblinear

## Changes

- **r-liblinear**: no longer held below 2.50 (the reason was conda-forge's
  native package, which no build uses any more). For 2.50 the patch has to
  change `src/newton.cpp`: there is no `src/tron.cpp` any more.
- **r-liblinear**: ships the licenses of the static libraries it is linked with
  (`license_file`).
