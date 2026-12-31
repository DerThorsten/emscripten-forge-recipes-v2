# openblas

## Known issues

- Threads flavor, openblas, scikit-learn, lightgbm, python-duckdb, pyarrow, opencv: serial: threading is compiled out. They work but never use a thread. pyarrow still reports 8 CPU threads (`pa.cpu_count()`, `pa.io_thread_count()`): Arrow built without threads takes that as its number of tasks at a time (upstream's fixed 8), no thread is behind it, and `set_cpu_count` only changes the number. In an environment that also has pandas and numexpr the same pyarrow work left 2 of 4 threads taken (presumably pyarrow imports pandas there, and pandas numexpr)

## Changes

- **openblas**: `openblas-dev` installs its license into
  `share/licenses/openblas-dev`, so that packages built with it can ship it.
  `openblas` ships the licenses of the static libraries it is linked with
  (`license_file`); the staging script saves them in `library-licenses`,
  because the outputs do not have the staging host.
