# r-openssl

## Changes

- **r-openssl** 3.0.0: the newest version again. It was held at 2.6.0 because
  of conda-forge's native openssl, which R loaded in the build of r-gert; no
  native R is used any more (`notes/cross-r-base.md`). The build number is 2:
  the channel still has builds 1 of 3.0.0, linked with OpenSSL 4.
- **r-openssl**: `libopenssl-static` in `host` without a version, so that the
  pin (3.5, the long-term version) applies; `>=4.0` took OpenSSL 4 next to
  the 3.5 of every other package. The new post-quantum functions need 3.5 or
  newer and are tested.
- **r-openssl**: every pull request that changes it also builds r-gert
  (`test-with`).
- **r-openssl** (2.6.0 build 3): no native `r-askpass` in `build` (the wasm R
  installs it).
- **r-openssl**: ships the licenses of the static libraries it is linked with
  (`license_file`).
