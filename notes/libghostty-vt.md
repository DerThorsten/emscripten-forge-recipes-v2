# libghostty-vt

## Changes

- **libghostty-vt**: in the threaded flavor zig compiles with
  `-Dcpu=baseline+atomics+bulk_memory` (wasm-ld: "--shared-memory is
  disallowed by ... ghostty-vt-static_zcu.o because it was not compiled with
  'atomics' or 'bulk-memory' features"). Build number 1: the channel has
  `libghostty-vt-dev` build 0 of an earlier port run whose other packages
  failed; `build` copies it into the output folder, the new build replaces
  the file and the test then fails with "hash mismatch" (the index still
  has the old checksum). `CFLAGS` without a bash array.
- **libghostty-vt** (`libghostty-vt-dev`, `libghostty-vt-static`): each
  installs the license into `share/licenses/<package name>`, so that packages
  built with it can ship it.
