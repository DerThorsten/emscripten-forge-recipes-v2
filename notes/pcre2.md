# pcre2

## Changes

- `libpcre2-static` installs its license into `share/licenses/libpcre2-static`
  so that packages linked with it can ship it. `libpcre2` and `libpcre2-dev`
  ship the licenses of the static libraries they are built with
  (`license_file`); the build script saves these for the outputs, which do
  not see its host environment.
- `libpcre2-static` pins bzip2 and zlib as wide as `variant.yaml` does.
