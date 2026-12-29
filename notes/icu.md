# icu

## Changes

- **icu**: `config/mh-linux` is copied to `config/mh-unknown` before the
  cross build: ICU's configure does not know the host
  `wasm32/wasm64-unknown-emscripten`, and the `mh-unknown` it then takes
  stops make ("configure could not detect your platform").
