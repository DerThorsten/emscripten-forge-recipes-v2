# pygame-ce

## Changes

- **pygame-ce**: emscripten 7 names the SDL2_image port `...-legacysjlj`
  (was `...-wasm-sjlj`), and the ports of the threads flavor `...-mt...`;
  the names in pygame's `meson.build` are changed to the ones that were
  built. The SDL ports are built through emcc (it builds the variant that
  goes with the compiler flags), the ports they need before, by embuilder.
