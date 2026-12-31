# arpack

## Known issues

- **arpack:** its C interface cannot be called (hidden string lengths of our
  flang); call the Fortran routines.

## Changes

- **arpack**: `compiler('fortran')` instead of `llvm-toolchain_<platform>`
  (not on our channel; needs flang build 1, which compiles its COMMON
  blocks). cmake gets `${CMAKE_ARGS}`. `test.sh` (it only set the other
  toolchain up) is replaced by a C program that computes eigenvalues with
  `dsaupd_` / `dseupd_`, in node. Not through arpack's C interface
  (`arpack.h`): see "Known, not fixed yet".
- **arpack**: its C interface (`arpack.h`, `dsaupd_c` and the others with
  string arguments) cannot be called: our flang gives a `bind(c)` procedure
  one hidden length argument per `character` argument, which the C header
  does not have (wasm-ld: "function signature mismatch: dsaupd_c", then
  "unreachable" at the call). Call the Fortran routines (`dsaupd_`, with the
  lengths at the end) instead.
- **arpack** (build 6): installs its license into
  `share/licenses/arpack-static`, so that packages linked with it can ship it.
