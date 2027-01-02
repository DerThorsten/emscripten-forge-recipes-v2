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
