# spiceypy

## Changes

- **spiceypy** (wasm64; the old repo did not build it there): its CMake
  downloads the 32 bit CSPICE toolkit for emscripten, where `SpiceInt` and
  f2c's `integer` are `long`, so 64 bit on wasm64, while spiceypy passes
  `c_int`: the first ctypes call failed ("Cannot convert 10 to a BigInt").
  On wasm64 the recipe now brings the 64 bit toolkit (`int`) as a second
  source and hands it over with `CSPICE_SRC`. wasm32 is unchanged. `python`
  in run, generic-testing added.
