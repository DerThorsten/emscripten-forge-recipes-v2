# r-mvtnorm

## Changes

- **r-mvtnorm**, **r-mclust**: `compiler('fortran')` instead of
  `llvm-toolchain_<platform>`, no `build.sh` (it only set that toolchain
  up). Tests check results of the Fortran code (`pmvnorm`, `pmvt`; `Mclust`
  finds three groups).
- **r-mvtnorm**: ships the licenses of the static libraries it is linked with
  (`license_file`).
