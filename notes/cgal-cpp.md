# cgal-cpp

## Changes

- **cgal-cpp**: was `noarch: generic` in a wasm folder; now a normal package
  built once for both ABI flavors (header-only), through `emcmake cmake
  ${CMAKE_ARGS}`. Its test brings a stand-in `BoostConfig.cmake`
  (`tests/boost`): CGAL's cmake files look for Boost in config mode and
  `libboost-headers` ships no cmake files. Users of CGAL's cmake files need
  the same until it does.
- **cgal-cpp** (build 1): installs its licenses into
  `share/licenses/cgal-cpp`, so that packages built with it can ship them.
