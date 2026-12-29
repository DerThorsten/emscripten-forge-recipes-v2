# lightgbm

## Changes

- **lightgbm**: `-pthread` is no longer stripped from its CMakeLists (the
  normal compiler removes it itself, the threaded one should keep it).
  OpenMP is still off.
  Build 1 (tests only): `test_lightgbm.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a fit in a Python thread, and that a
  fit takes no thread and gives the same result with `n_jobs` unset, 1
  and 64.
- **lightgbm**, **iminuit** (scikit-build-core): `cmake --version` runs once
  before pip. scikit-build-core gives cmake 5 seconds to answer and then
  says "Could not find CMake"; the first start of a new cmake can take
  longer. **iminuit**: `pybind11_DIR` from the build environment.
