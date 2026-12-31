# arrow

## Changes

- **arrow**: `python` in host of `pyarrow`; the `cmake --version` warm-up.
- **arrow** (second try): `boost-cmake/BoostConfig.cmake`, a stand-in passed
  as `Boost_DIR`: cmake 4 has no FindBoost module and `libboost-headers`
  ships no cmake files.
- **arrow** (build 1, only the test of `pyarrow` changed): the test says
  that pyarrow is serial in both flavors and takes no thread of the pool:
  group by, sort, Parquet and CSV reading with `use_threads=True`, also
  with `set_cpu_count(64)` and `set_io_thread_count(64)`, on the main
  thread and in a Python thread. The thread counts pyarrow reports (8) are
  what Arrow without threads uses as its number of tasks at a time, not
  threads.
- **arrow** (build 2): each `arrow-cpp-*-static` package installs the license
  into `share/licenses/<its name>`, and `pyarrow` ships the licenses of the
  static libraries it is linked with (`license_file`). The pins of utf8proc,
  brotli, zlib and bzip2 are as wide as those in `variant.yaml`.
