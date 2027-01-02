# lxml

## Changes

- **lxml**: ships the licenses of the static libraries it is linked with
  (`license_file`). Its zlib and libxslt pins are as wide as those
  in `variant.yaml`.
- No `libiconv-static`: our libxml2 is built without iconv, so nothing of it
  was in the package (its license would be LGPL).
