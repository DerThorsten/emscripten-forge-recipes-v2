# singular

## Changes

- **singular**: `libsingular-static` installs its license into
  `share/licenses/libsingular-static`. All packages ship the licenses of the
  static libraries Singular is linked with (`license_file`); the staging build
  keeps them in `library-licenses`, because the libraries are not installed any
  more when `singular` and `singular-data` are packaged.
