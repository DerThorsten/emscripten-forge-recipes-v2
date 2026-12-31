# libcadabra2

## Changes

- **libcadabra2** (`libcadabra2-static`): no Python (patch `0001`; the library
  does not use it and was built once per Python version). Two installed
  headers included pybind11, so no program could include `cadabra2++.hh`
  (same patch). Licence `GPL-3.0-or-later`, as `cadabra2`. New test: upstream's samples with known
  results. No threads in either flavor: the two loops that can be parallel
  need the C++17 execution policies, which libc++ on emscripten lacks.
- **libcadabra2** (`libcadabra2-static`): installs its license into
  `share/licenses/libcadabra2-static`, so that packages linked with it can
  ship it.
