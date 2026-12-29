# scikit-plots

## Changes

- **scikit-plots**: built without OpenMP: meson found it (emcc takes
  `-fopenmp`), and with it every module imports a shared memory, which the
  no-threads Python cannot load.
