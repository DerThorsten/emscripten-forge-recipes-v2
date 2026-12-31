# cvxopt

## Changes

- **cvxopt** (new): linked with `--fatal-warnings`: a function declared
  otherwise than it is defined (BLAS, LAPACK, SuiteSparse, GLPK, ...) is only
  a warning of wasm-ld and stops the program when it is called. `CFLAGS` is
  unset instead of set to Python's flags (the same result, both platforms).
  Tests added: complex matrices, cone programs, threads.
- **cvxopt** (build 1): ships the licenses of the static libraries it is
  linked with (`license_file`).
