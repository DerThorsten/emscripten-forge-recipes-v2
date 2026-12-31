# libogg

## Changes

- **libogg**, **libvorbis** (new in the old repo): static only, no thread
  code. Built from the release archives (with a checksum) and not from the
  git server, which answered 502 now and then. `sed -i.bak` in the scripts (works on macOS too). `libvorbis-static`
  depends on `libogg-static` with an upper bound. The tests check data:
  packets through ogg pages and back, and a second of sound encoded and
  decoded with `libvorbisfile`.
- **libogg**: installs its license into `share/licenses/libogg-static`, so
  that packages linked with it can ship it.
