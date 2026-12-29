# nlopt

## Changes

- **nlopt**: the output `libnlopt-static` is gone from this recipe. The
  recipe `libnlopt` builds the same package (same source, same cmake call);
  the old repo had both, and lint (`duplicate-package`) rejects that.
  Build 1: the Python package listed no compiler, so it had no ABI flavor:
  it was built once, without threads, and did not load in the threads Python
  ("mismatch in shared state of memory"). With `compiler('c')` and
  `compiler('cxx')` in `build` it has both flavors.
