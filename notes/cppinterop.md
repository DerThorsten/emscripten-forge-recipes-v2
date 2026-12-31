# cppinterop

## Changes

- **cppinterop**: `generic-testing --allow-pthread` added (as clang). Built
  in both flavors.
- **cppinterop** (build 2): rebuilt with `clang-interpreter-static` 7 (it
  contains the interpreter); nothing else changed. (There is no build 1 on
  the channel: that number was used up by local builds.)
- **cppinterop** (build 3): ships the licenses of the static libraries it is
  linked with (`license_file`).
