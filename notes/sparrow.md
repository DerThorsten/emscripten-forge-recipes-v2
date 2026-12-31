# sparrow

## Changes

- **sparrow**: new patch `0001`: `float16_t.hpp` includes `<exception>` (it
  calls `std::terminate`; the header is installed, so users had the same
  error). The test's cmake call passes `${CMAKE_ARGS}` (wasm64).
- **sparrow**: `sparrow-static` installs its license into
  `share/licenses/sparrow-static`; both packages ship the licenses of the
  static and header-only libraries they are built with (`license_file`).
