# libflang-rt

## Changes

- **libflang-rt**, **openblas** (ported): also built in the threaded flavor
  (the old comment that flang cannot build for shared memory did not hold:
  both pass their tests). Threaded openblas is built with `USE_LOCKING=1`:
  it stays single-threaded inside, but several Python threads may call it.
- **libflang-rt**: the test changed its JS with `sed -i`, which fails on
  macOS; it uses python now.
