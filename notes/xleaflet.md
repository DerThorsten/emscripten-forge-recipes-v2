# xleaflet

## Known issues

- **xleaflet:** built against xwidgets 1.0 with a patched version check;
  nothing runs it.

## Changes

- **xleaflet**: built against `xwidgets` 1.0 (asked for `>=0.31.1,<0.32`,
  which the channel does not have): new patch `xwidgets-1.patch` sets the
  version cmake asks for. Upstream 0.22.1 has no release for xwidgets 1.0;
  it compiles unchanged, nothing runs it (the test only checks the files).
- **xleaflet**: ships the licenses of the static and header-only libraries it
  is built with (`license_file`).
