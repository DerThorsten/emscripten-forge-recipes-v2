# r-gert

## Upstream

- [ ] `0002-Support-libgit2-2.0.patch`: the callback for the checkout progress
  returns an `int` in libgit2 2.0. It compiles with libgit2 1.9 too.

## Changes

- **r-gert**: a test that commits, merges and stashes.
- **r-gert** (build 3): no native R packages in `build` (the wasm R installs
  it, see `notes/cross-r-base.md`). With them went the upper limit of
  `r-openssl` in `host` (only the native openssl 2.x could not load 3.0.0)
  and the skip for R 4.6 (conda-forge had no native packages for it).
- **r-gert**: ships the licenses of the static libraries it is linked with
  (`license_file`).
- **r-gert**: `r-openssl >=2.0.3,<3` in `host`. The spec had no upper limit,
  so the pin did not apply and the build took `r-openssl 3.0.0`, which is
  still on the channel although the recipe went back to 2.6.0; lazy loading
  then failed with "no such symbol R_kem_decapsulate". The limit can go when
  the 3.0.0 builds are deleted from the channel.
