# gsl

## Changes

- **gsl** (`gsl-static`): a test that compiles and runs a program (Bessel
  function, normal distribution, integration, BLAS dot product) in node;
  `set -e` in `build.sh`.
- **gsl** (`gsl-static`): installs its license into
  `share/licenses/gsl-static`, so that packages linked with it can ship it.
- New output `gsl`: the shared libraries `lib/libgsl.so` and
  `lib/libgslcblas.so`. gsl is GPL; a package linked with them does not
  contain its code (galpy). Made from the static libraries: gsl's libtool
  makes no shared ones for emscripten.
