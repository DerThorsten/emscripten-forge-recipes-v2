# frobby

## Changes

- **frobby**: `libfrobby-static` installs its license into
  `share/licenses/libfrobby-static`, so that packages linked with it can ship
  it. `frobby` ships the licenses of the static libraries it is linked with
  (`license_file`).
