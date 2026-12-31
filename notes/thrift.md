# thrift

## Changes

- **thrift, soplex, cgal-cpp, cadabra2, arrow**: asked for `boost-headers`
  (cadabra2: `boost-config`, `boost-core`, ...), packages no recipe builds
  any more; it is `libboost-headers`.
- **thrift**: `python` in host of the Python output; the test's cmake call
  passes `${CMAKE_ARGS}` (wasm64).
- **thrift**: `thrift-cpp-static` installs its license into
  `share/licenses/thrift-cpp-static`, so that packages linked with it can ship
  it.
