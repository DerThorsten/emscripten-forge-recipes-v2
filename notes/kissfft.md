# kissfft

## Changes

- **kissfft**: the test's cmake call passes `${CMAKE_ARGS}` (on wasm64 it
  could not read the package's cmake config, which says 8-byte pointers).
