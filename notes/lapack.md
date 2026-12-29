# lapack

## Changes

- **lapack** (`libblas-static`, `libcblas-static`, `liblapack-static`): the
  flang flags above. New test: a C program solves a system with `dgesv` and
  checks it with `dgemv` and `ddot`, in node.
