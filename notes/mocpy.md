# mocpy

## Known issues

- Threads flavor, mocpy: build 2: serial on every wasm target (wasm64 had thread pool errors)

## Changes

- **mocpy** (build 3, tests only; the package is as in the next entry): the
  two test files are one, `test_import_mocpy.py`, with the `thread_pool`
  fixture of pytester in place of the hand-made parking of threads, run as
  `pytester --pool 4 8/4`. It asserts: first import and the cone
  computations in a Python thread take only that thread; no thread is kept
  after a call with `n_threads` None, 1, 2 or 64; every thread of the pool
  computes at the same time. Measured: mocpy takes 0 threads with 4 threads
  / 2 cores and 8 / 4.
