# logbook

## Upstream

- [ ] **logbook**, **tinyarray**: object layout on wasm.

## Changes

- **logbook** (build 1), patch `0001`: the Cython speedups read the size of
  their cache (a dict) with `PyList_GET_SIZE`; on wasm64 that aborted the
  first log call (`Assertion failed: PyList_Check(op)`). Should go upstream.
- **logbook** 1.10.1 (version update, 2026-12-26): since 1.9 the compiled
  module `logbook._speedups` is Rust (pyo3), not Cython. Build requirements
  `setuptools-rust`, `rust-nightly` and `cargo-bundle-licenses` instead of
  `cython` (as bcrypt and tiktoken); the licenses of the Rust crates are in
  the package (`THIRDPARTY.yml`); `typing_extensions` in run. Patch `0001`
  is gone with the Cython file it changed. The test uses the new signature
  of `group_reflected_property`.
