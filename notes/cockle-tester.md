# cockle-tester

## Changes

- **cockle-tester** (build 1): the bundled cockle is patched in `build.sh`.
  cockle 1.10.1 decodes a command's output straight from its memory
  (`TextDecoder.decode` on a `subarray`); for a command built with threads
  that memory is a SharedArrayBuffer, which browsers refuse, so every line
  the command printed became a TypeError (coreutils with threads: 16 of 28
  checks failed). The patch copies the bytes when the memory is shared. Its
  own test takes cockle_fs from 7x-experimental (was 6x).
