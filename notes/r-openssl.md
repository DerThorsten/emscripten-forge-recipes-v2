# r-openssl

## Changes

- **r-openssl** (build 3): no native `r-askpass` in `build` (the wasm R
  installs it, see `notes/cross-r-base.md`). The reason below for staying at
  the version of conda-forge's native package is gone with that; the version
  is not changed here.
- **r-openssl**: back from 3.0.0 to 2.6.0, the version conda-forge has
  natively, for the same reason as r-vctrs. r-gert did not build: lazy
  loading runs our R code of openssl on the native library, and 3.0.0 names
  functions that 2.6.0 does not have ("no such symbol R_kem_decapsulate in
  package .../openssl/libs/openssl.so"). The recipe stays below 3
  (`version-updates`) until conda-forge moves. The 3.0.0 builds on the
  channel have to be deleted, or the next build of r-gert takes them again.
  **r-gert**, **r-usethis**: unchanged, they build with it.
- **r-openssl**: ships the licenses of the static libraries it is linked with
  (`license_file`).
