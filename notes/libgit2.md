# libgit2

## Changes

- **libgit2** (`libgit2-static`): installs its license into
  `share/licenses/libgit2-static`, so that packages linked with it can ship it.
  `zlib-static` may be any 1.x and `pcre2-static` any 10.x at runtime, as
  their pins.
