# libopus

## Changes

- **libopus** (new in the old repo): static only, no thread code.
  Built from the release archive, as libogg. `sed -i.bak` in the script (works on macOS too). The test encodes and
  decodes a second of stereo sound and compares it. It is linked with
  `-sSTACK_SIZE=2mb`: opus has its buffers on the stack, with emscripten's
  default of 64 KB it ends with "memory access out of bounds".
- **libopus**: installs its license into `share/licenses/libopus-static`, so
  that packages linked with it can ship it.
