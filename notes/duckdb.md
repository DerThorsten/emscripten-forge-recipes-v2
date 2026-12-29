# duckdb

## Changes

- **duckdb** (`python-duckdb`) 1.5.2 -> 1.5.3, from the old repo with
  `emforge port update`, nothing of ours on top. The old repo dropped
  `emscripten-scheduler.patch` (1.5.3 checks `__EMSCRIPTEN__` itself) and
  the last hunk of `emscripten-python-target.patch`. Both flavors still
  build with `DISABLE_THREADS=ON`: the threads flavor starts no threads.
  Nothing depends on it.
  1.5.3 -> 2.0.1 (version update, 2026-12-26): 2.0 has another build
  (nanobind instead of pybind11, the numpy headers, its own build backend).
  Both patches are gone (`emscripten-python-target.patch` was for pybind11,
  the thrift `operator==` is upstream). `nanobind >=3.0` and `numpy` in
  build, `numpy` in host (so numpy is a run requirement now, from its run
  export); `nanobind_DIR` is passed to cmake (it only looks in the host
  prefix); `wheel.py-api=""`: the full Python API, one build per Python
  version as before (upstream's default is one stable ABI wheel). Threads
  as before (`DISABLE_THREADS=ON` in both flavors).
  Build 1 (tests only): `test_duckdb.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a query in a Python thread, that
  `threads` is 1, that more is an error (`NotImplementedException ...
  compiled without threads`) and no thread is taken, and that every thread
  of the pool can query one database with a cursor of its own.
