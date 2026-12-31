# libwebp

## Changes

- **libwebp** (build 1): only a new test (encode and decode with the flags of
  `pkg-config`, with threads also in libwebp's worker threads). The `sed`
  lines of the old repo for the `.pc` files are not taken: the prefix in
  them is replaced when the package is installed, and `include/webp` in
  `libsharpyuv.pc` is upstream's (`#include "sharpyuv/sharpyuv.h"`).
- **libwebp**: installs its license into `share/licenses/libwebp-static`, so
  that packages linked with it can ship it.
