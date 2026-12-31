# boost-cpp

## Changes

- **boost-cpp** (build 2): patch `safe_numerics/checked_result_operations.hpp`
  to include `<exception>`. It calls `std::terminate`, which the libc++ of
  emscripten 7 no longer brings in through other headers, so every user of
  the header (and the recipe's own test) failed to compile. Upstream has the
  same fix on `develop`; drop the patch with the boost release that has it.
  The tests also get `cmake` in their requirements (and the generator
  `scripts/gen_boost_deps.py` writes it): they used whatever cmake was on the
  machine.
- **boost-cpp** (build 3): `libboost-headers` and `libboost-static` install the
  license into `share/licenses/<their name>`, so that packages built with them
  can ship it. The pins of bzip2 and zlib are as wide as those in
  `variant.yaml`. The generator writes both.
