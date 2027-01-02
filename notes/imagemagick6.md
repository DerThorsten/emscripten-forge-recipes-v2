# imagemagick6

## Changes

- **imagemagick6** (`imagemagick-static` 6.x): installs its license into
  `share/licenses/imagemagick-static`, so that packages linked with it can
  ship it. `zlib-static` and `libbzip2-static` may be any 1.x at runtime, as
  their pins.
- License: `ImageMagick` (the file `LICENSE`), not AGPL-3.0 as the old repo
  said. It has no copyleft.
