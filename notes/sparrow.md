# sparrow

## Changes

- **sparrow**: new patch `0001`: `float16_t.hpp` includes `<exception>` (it
  calls `std::terminate`; the header is installed, so users had the same
  error). The test's cmake call passes `${CMAKE_ARGS}` (wasm64).
