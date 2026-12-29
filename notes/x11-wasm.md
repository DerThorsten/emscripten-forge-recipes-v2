# x11-wasm

## Changes

- **x11-wasm**: compiled with `-pthread` and told its users to link with
  `-pthread -sPROXY_TO_PTHREAD` in every build. Now only the threaded
  flavor does (the compiler adds `-pthread` there by itself);
  `share/x11-wasm/link-flags.txt` of the normal flavor has the
  single-threaded flags. The test links the threaded program in the
  threaded flavor only, and one with the flags of `link-flags.txt`.
