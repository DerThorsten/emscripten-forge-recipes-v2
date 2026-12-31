# lapack

## Changes

- **lapack** (`libblas-static`, `libcblas-static`, `liblapack-static`): the
  flang flags above. New test: a C program solves a system with `dgesv` and
  checks it with `dgemv` and `ddot`, in node.
- **lapack**: each of the three packages installs the license into
  `share/licenses/<package name>`, so that packages linked with it can ship it.
