# cdshealpix

## Known issues

- Threads flavor, cdshealpix: build 3: serial on every wasm target (wasm64 had thread pool errors): takes no thread, `num_threads` is accepted and not used

## Changes

- **cdshealpix**, **mocpy** (build 2 each; 1 was a local build): the
  bindings and the Rust crates `cdshealpix` and `moc` use rayon, except where
  `target_arch = "wasm32"`: there the same loops run on the calling thread.
  wasm32 was therefore fine in both flavors, wasm64 was not. cdshealpix
  built a new pool in every call (`num_threads=0`: one thread per core) and
  unwrapped the result: `pyo3_runtime.PanicException ... ThreadPoolBuildError
  ... Resource temporarily unavailable` when the pthread pool of the runtime
  had fewer threads (seen with 4 free threads and 10 cores, wasm64 threads;
  without threads no thread can start at all). mocpy asks for 8 threads by
  default (`num_threads` knows no emscripten), and `moc` also uses rayon's
  global pool. `build.sh` now replaces `target_arch = "wasm32"` by
  `target_family = "wasm"` in the binding and the vendored crates, so wasm64
  runs the code wasm32 always ran; `num_threads` / `n_threads` are accepted
  and ignored, as on wasm32. New tests with 4 free threads (the old ones only
  imported the package).
- **cdshealpix** (build 3, tests only): the two test files are one,
  `test_import_cdshealpix.py`, with the `thread_pool` fixture of pytester in
  place of the hand-made parking of threads, run as `pytester --pool 4 8/4`.
  It asserts: first import and a round trip in a Python thread take only
  that thread; no thread is kept after a call with `num_threads` None, 1, 2
  or 64; every thread of the pool computes at the same time. Measured:
  cdshealpix takes 0 threads with 4 threads / 2 cores and 8 / 4.
- **cdshealpix, mocpy**: as the Rust packages above (C compiler,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR`).
