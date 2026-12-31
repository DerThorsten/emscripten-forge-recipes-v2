# ripgrep

## Changes

- **ripgrep**: the link flags are added to
  `CARGO_TARGET_WASM{32,64}_UNKNOWN_EMSCRIPTEN_RUSTFLAGS` instead of
  `RUSTFLAGS`: with `RUSTFLAGS` set cargo ignores the per-target flags, and
  the threaded flavor would be built without atomics. Tests: `run_modularized`
  and `cockle-tester` are not ported; `test_rg_node.cjs` runs `rg.js` in node
  (version, PCRE2, matches, exit codes, a directory with ignore and hidden
  files). `test_rg.mjs` (cockle) is kept but unused until cockle-tester is
  ported. Build number 2 (local rebuilds). Build 4 (3 was local): built for
  wasm64 again (it was skipped there until rust-nightly build 5); the test also checks
  `--max-filesize`, which needs the file sizes from `stat()`.
- **ripgrep**: ships the licenses of the static libraries it is linked with
  (`license_file`).
