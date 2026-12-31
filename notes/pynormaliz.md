# pynormaliz

## Changes

- **pynormaliz**: `flint` was twice in the libraries the build script adds
  to `setup.py` (wasm-ld: "duplicate symbol: flint_malloc", ...: a side
  module takes the whole archive each time), and libeantic.a has a few
  functions that flint 3 has too (`-Wl,--allow-multiple-definition`). The
  test computes a Hilbert basis (it only imported).
- Ships the licenses of the static libraries it is linked with
  (`license_file`). Pins normaliz to its minor version, as `variant.yaml`
  does.
