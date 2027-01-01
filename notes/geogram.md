# geogram

## Upstream

- [ ] **PlathC/grampy**: `geogram.initialize()` (run at import) calls
  `GEO::initialize(GEO::GEOGRAM_INSTALL_ALL)`, which installs geogram's
  signal, `std::terminate` and `new` handlers in the Python process. Its
  terminate handler calls `exit(1)`; in the browser that ran into
  `std::terminate` again and again until "Maximum call stack size exceeded",
  which hid the first error. A Python module should not install them
  (`GEOGRAM_INSTALL_NONE`, or without `GEOGRAM_INSTALL_HANDLERS`). Not
  changed here.

## Changes

- **geogram**: `-include alloca.h -include cstdlib` (nanobind calls
  `alloca`, `malloc`, `free` and `abort` without the headers).
- **geogram** (build 2), threads flavor: the test ended with "Abnormal
  program termination: function terminate() was called" (many times) and
  "Maximum call stack size exceeded" once pytester had a pool of 4 threads.
  The cause and the fix are in **libgeogram** (`notes/libgeogram.md`); the
  recipe only has new tests: first import in a Python thread, no thread kept
  after a computation, and a computation while only 1 or no thread is left. Every
  computation of the test uses geogram's threads (seen with a print in
  `pthread_create`'s caller: groups of 2, 2, 4 and 8 tasks in the first
  Voronoi diagram of 50 seeds); the tests cannot see that from Python, the
  test of libgeogram checks it.
