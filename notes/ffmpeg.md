# ffmpeg

## Changes

- **ffmpeg**: installs its license into `share/licenses/ffmpeg-static`, so
  that packages linked with it can ship it.
- **ffmpeg** (build 3): libaom, libx264, libvpx, libwebp, libopus and
  libvorbis enabled, from the old repo (9126). Not taken: its `sed` over the
  `.pc` files of the libraries in the host environment. Their prefix is
  replaced when they are installed, and a build does not change files of
  other packages. The run pins of the codec libraries are as wide as
  `pins.yaml` has them.
