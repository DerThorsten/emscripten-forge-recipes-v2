# libbrial

## Upstream

- [ ] **BRiAl**: the cache key of an operation is the address of a function
  that only returns NULL; where equal functions are merged, operations share
  their cached results. Our patch: `libbrial/patches/0001`.

## Changes

- **libbrial**: compiled with `-include ctime` (`std::time` in
  `interpolate.cc`). `libboost-headers` is a run dependency (`polybori.h`
  includes boost headers). New test: a program computes in a Boolean
  polynomial ring, in node.
- **libbrial** build 2: wrong results in a Python module (`y+z` after `y*z`
  gave `y*z`). brial's cache uses the address of an empty function as the key
  of an operation; in a side module functions with the same content get one
  address (a program is not affected). Patch 0001 gives each its own content.
  Compiled with `-O2` now; it was built without optimization.
- **libbrial** build 3 (`libbrial-static`): installs its license into
  `share/licenses/libbrial-static`, so that packages linked with it can ship
  it. The upper bound of `m4ri-static` at runtime keeps one version part, as
  its pin.
