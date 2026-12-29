# numexpr

## Known issues

- Threads flavor, numexpr: build 2: one thread per reported core, started at import and kept (`import numexpr`, or `import pandas` with numexpr installed, takes 2 of the 4 threads of a kernel); no `exit` when a thread cannot start

## Changes

- **numexpr** (build 1): in a threads kernel `import numexpr` (and with it
  `import pandas`) ended the kernel: numexpr starts one thread per core at
  import and calls `exit` when `pthread_create` fails, and the pthread pool
  of pyjs has 4 threads. Patch: on emscripten one thread unless asked for
  more (`set_num_threads`, `NUMEXPR_NUM_THREADS`), at most 4
  (`NUMEXPR_MAX_THREADS`); a thread that cannot start is a `RuntimeError`
  (the threads started so far are given back, numexpr goes on with one),
  more than the maximum a `ValueError` (it was a line on stderr and a
  return value of -1). No threads flavor: as before, but
  `set_num_threads(2)` raises instead of ending the process. New test in the
  threads flavor with 4 free threads (see below), with pandas.
- **numexpr** (build 2): no thread numbers of our own any more. The default
  is numexpr's: one thread per core the runtime reports (2 in a kernel with
  its 4 threads), or `NUMEXPR_NUM_THREADS` / `OMP_NUM_THREADS`; the maximum
  is upstream's 64 (`NUMEXPR_MAX_THREADS`). What stays of the patch
  (renamed `0001-no-exit-when-a-thread-cannot-start`): a thread that cannot
  start is a `RuntimeError`; at import it is a warning and numexpr goes on
  with one thread. numexpr starts its threads at import and keeps them, so
  `import numexpr` (and `import pandas` when numexpr is installed) takes 2
  of the 4 threads of a kernel. The test says `NUMEXPR_NUM_THREADS=2` (its
  runtime reports 8 cores) and checks the default with the whole pool free.
