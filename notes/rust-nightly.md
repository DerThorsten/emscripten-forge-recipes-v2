# rust-nightly

## Known issues

- **Rust:** a recipe that sets plain `RUSTFLAGS` loses the thread flags; use
  `CARGO_TARGET_<TARGET>_RUSTFLAGS`.

## Upstream

- [ ] **rust-lang/libc**: wrong types and structs on
  `wasm64-unknown-emscripten` (`nlink_t`, `blksize_t`, `clock_t`,
  `suseconds_t`, `stat`, `timeval`, `msghdr`, `statvfs`, `sem_t`, pthread
  alignment). Our patch: `rust-nightly/patches/0001`.
- [ ] **rust** (`-Zbuild-std`): takes `libc` from crates.io, not from the
  vendor folder of `rust-src`.

## Changes

- **rust-nightly**, **maturin**, **rpds-py**: Rust packages need
  `${{ compiler("c") }}` (emcc links them; it also gives the ABI pin). No
  `rustup` in build scripts. The threaded flavor builds Rust's standard
  library from source with `+atomics,+bulk-memory`: the prebuilt one has
  none, and the link fails ("--shared-memory is disallowed").
- **rust-nightly** (build 2): built once, not once per Python
  (`python >=3.12` in build). Its activation now sets the thread flags
  itself when the threaded compiler is active (std built from source,
  `+atomics,+bulk-memory`, for the emscripten targets only); its scripts are
  named `*_zz-rust-nightly.sh` so they run after the compiler's. A recipe
  that sets plain `RUSTFLAGS` loses these flags (cargo ignores the
  per-target ones then).
- **rust-nightly** (build 5; 3 and 4 were local builds): on wasm64 the libc crate vendored in the Rust
  source did not match emscripten 7.0.5's C headers. `struct stat` had
  `st_size` at offset 24 instead of 32 (`nlink_t` is `unsigned long`,
  `blksize_t` is `int`), so `std::fs::metadata().len()` was 0 for every
  file (ripgrep's default mmap search found nothing). A comparison of 70
  structs and 41 types (C and Rust programs that print sizes, alignments
  and field offsets) found more on wasm64: `clock_t` and `suseconds_t` are
  `int` (`struct tms`, `timeval.tv_usec`), `msghdr` and `cmsghdr` lack the
  padding of 64-bit musl, `statvfs` has a padding field that only 32-bit
  has, `sem_t` is 32 bytes, and `pthread_mutex_t`, `pthread_rwlock_t` and
  `cpu_set_t` are 8-byte aligned. wasm32 matched already and is unchanged.
  New patch `0001-libc-emscripten-wasm64-types-and-structs-as-in-the-C-headers.patch`;
  It patches the copy in `library/vendor` (shipped in rust-src); `build.sh`
  copies the file to `vendor/` (x.py builds the prebuilt std from there)
  and updates both `.cargo-checksum.json` files. `-Zbuild-std` (threaded
  flavor) does not use rust-src's vendor folder: it downloads std's
  dependencies from crates.io. So `build.sh` adds
  `libc = { path = 'vendor/libc-0.2.191' }` to std's `[patch.crates-io]`
  in the installed `library/Cargo.toml`. The test runs that comparison
  (`tests/libc_abi.py`) for wasm32 and wasm64 and reads a file's size
  through `std::fs::metadata` (`tests/stat_size.rs`), with the prebuilt std
  for wasm32 and wasm64 and with `-Zbuild-std` for wasm64. Crates that call
  libc themselves still get it from crates.io, unpatched: on wasm64 their
  `stat` etc. stay wrong until libc is fixed upstream. Rust packages whose
  wasm64 builds were made with build 2 are rebuilt with a raised build
  number (wasm64 only; their wasm32 packages were fine).
