# r-mvtnorm

## Changes

- **r-mvtnorm**, **r-mclust**: `compiler('fortran')` instead of
  `llvm-toolchain_<platform>`, no `build.sh` (it only set that toolchain
  up). Tests check results of the Fortran code (`pmvnorm`, `pmvt`; `Mclust`
  finds three groups).
