# xgboost

## Known issues

- Threads flavor, xgboost: 3.5.0: keeps (reported cores - 1) threads from its first parallel call on (1 in a kernel), whatever `nthread` says; takes what it gets, also none. Reading a text file or external memory takes more threads during the call. Not run in a real kernel

## Upstream

- [ ] **xgboost** (3.5.0): `ThreadPool` ends the program when a later thread
  of a new pool cannot be started (the started ones are not joined), and
  needs all threads it asks for. **dmlc-core**: `TextParserBase::FillData`
  starts a thread for a single block. Our patches: `xgboost` 0001, 0002.

## Changes

- **xgboost**: `-include exception` (`xgboost/span.h` calls
  `std::terminate` without the header). 3.0.2 -> 3.0.3 from the old repo
  (9354, `emforge port update`): version and checksum only; still serial
  (`use_openmp=false`, `DMLC_ENABLE_STD_THREAD=0`) in both flavors. The
  metapackage `xgboost` pins `py-xgboost` exactly and is an output of the
  same recipe; nothing else depends on it.
  Build 1 (tests only): `test_xgboost.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a training in a Python thread, that
  `build_info()` says no OpenMP, and that a training takes no thread and
  gives the same result with `nthread` unset, 1 and 64.
  3.5.0: uses threads in the threads flavor, through the thread pool that
  upstream has now as another choice than OpenMP (`USE_THREADPOOL`), and
  `DMLC_ENABLE_STD_THREAD=1`; one worker per reported core, less the caller,
  kept. New patch `0001-threadpool-takes-the-threads-it-gets`: fewer free
  threads (or none) is no error. Upstream builds with scikit-build-core, so
  the packager patch is gone, and so is `-include exception` (fixed
  upstream). Without threads still serial; patch
  `0002-text-parser-one-block-needs-no-thread` makes reading a text file
  work there ("thread constructor failed").
