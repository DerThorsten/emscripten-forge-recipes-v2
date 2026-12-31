# x11-wasm

## Changes

- **x11-wasm**: compiled with `-pthread` and told its users to link with
  `-pthread -sPROXY_TO_PTHREAD` in every build. Now only the threaded
  flavor does (the compiler adds `-pthread` there by itself);
  `share/x11-wasm/link-flags.txt` of the normal flavor has the
  single-threaded flags. The test links the threaded program in the
  threaded flavor only, and one with the flags of `link-flags.txt`.
- **x11-wasm**: the package is named `x11-wasm-static` (it ships `libX11.a`
  and others). The files in it keep their names (`share/x11-wasm/`).
- **x11-wasm**: the `sed` calls of `build.sh` also work on a Mac (`sed -i`
  without a suffix stopped the build there, and `\b` is not known).
