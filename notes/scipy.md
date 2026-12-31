# scipy

## Known issues

- Threads flavor, scipy: build 3: `scipy.fft` keeps (reported cores - 1) threads from its first transform on (1 in a kernel) and takes what it gets; HiGHS keeps a worker per two reported cores less the caller (none in a kernel, 1 with 4 cores; per Python thread that solves); `mmread` / `mmwrite` take a thread per reported core during a call, or what is free, or none. HiGHS option `threads` above what is free: no abort any more, but no solve (status 4), and the scheduler holds every free thread for the rest of the session (scipy has no reset)

## Changes

- **scipy** (ported): also built in the threaded flavor (needs
  emscripten-core build 9, see above). The test suite leaves out
  `test_10_finite_time` (shgo): it expects a finer clock than the browser
  gives.
- **scipy**: the full test suite (`scipy-tests`) runs in one mode only, in a
  worker without preloading (how a kernel runs), not in all three: three
  runs of up to 15 minutes for each of 4 variants took CI 2 h 50 min per
  platform. The short test of `scipy` still runs in all three modes.
- **scipy**: `pybind11` comes from the build environment (header-only; the
  conda-forge package cannot be installed for emscripten). `scipy-tests`
  no longer needs `gmpy2` (not ported).
- **scipy** (build 1), threads flavor in a kernel with 4 pool threads:
  - `scipy.fft`: every call raised `RuntimeError: thread constructor failed`
    (also `scipy.signal.fftconvolve`): ducc creates a pool of cores - 1
    threads at the first call, for any `workers`. `0006-Disable-threads`
    only hides meson's thread dependency. Patch 0020: ducc sees one
    hardware thread on emscripten, so its pool is empty and `workers` is
    clamped to 1. Its mutexes stay (`DUCC0_NO_LOWLEVEL_THREADING` would
    remove them, and Python threads share the plan cache).
  - HiGHS (`linprog`, `milp`): the first call started (cores + 1) / 2 - 1
    threads and kept them, so no Python thread could start afterwards.
    Patch 0019: one thread by default on emscripten.
  - `scipy.io.mmread` / `mmwrite`: one thread per core in each call (the
    upstream tests are skipped on wasm for that). Patch 0021: no threads
    on emscripten; they now work in both flavors.
  - New test in the threads flavor with 4 free threads.
  - Build 2, no fixed number where the library can live with a thread that
    does not start:
    - `scipy.fft`: the pool has ducc's own size again, the cores the runtime
      reports less one (`DUCC0_NUM_THREADS` / `OMP_NUM_THREADS` lower it): 1
      thread in a kernel with its 4 threads, made at the first transform and
      kept; `workers=2` or `-1` then uses 2 threads. Patch 0020 (replaces
      the old one): the pool takes the threads it gets, down to none
      (transforms then run on the calling thread). ducc's constructor
      throws and joins what it started, so trying again with fewer is safe.
    - HiGHS stays at one thread by default (patch 0019, reason rewritten):
      a thread that cannot start ends the program (the constructor of
      `HighsTaskExecutor` leaves the started `std::thread`s unjoined:
      `std::terminate`), and the threads are never given back. Upstream's
      rule, (cores + 1) / 2, is 1 as well for the 2 cores of a default
      kernel; the option `threads` still asks for more.
    - `mmread` / `mmwrite` stay without threads (patch 0021, reason
      rewritten): each call makes a pool of one thread per core, and its
      constructor (`task_thread_pool`) ends the program the same way when a
      thread does not start.
    - Tests: `test_scipy_threads.py` says `DUCC0_NUM_THREADS=2` (its runtime
      reports up to 8 cores) and expects one thread kept by `scipy.fft`;
      new `test_scipy_fft_no_thread.py` (every thread of the runtime busy
      at the first transform).
  - Build 3, the two fixed numbers left are gone; the causes are fixed:
    - HiGHS: patch 0019 (replaces the old one, the same as highspy's
      `0003`): the scheduler starts its threads first and takes the size of
      those that started. The default is upstream's again, a worker per two
      reported cores with the caller as one: no thread in a kernel, 1 kept
      with 4 cores. The option `threads` above what is free no longer ends
      the program: HiGHS does not solve (status 4) and its scheduler keeps
      every free thread (scipy cannot reset it).
    - `mmread` / `mmwrite`: patch 0021 (replaces the old one): the pool of
      each call (`task_thread_pool`) takes the threads it gets; with none
      the body is read / written on the calling thread, also in the flavor
      without threads. `PARALLELISM` is 0 again: a thread per reported core
      in each call, given back at its end.
    - Tests: the thread tests are in `test_scipy.py` (markers, `thread_pool`,
      `--pool 4 8/4`); they say how many threads each part keeps, that
      `scipy.fft` is faster with its threads, and how many threads `mmread`
      / `mmwrite` hold during a call. `test_scipy_no_thread_left.py` (own
      runtime) replaces `test_scipy_fft_no_thread.py`.
- **scipy**: ships the licenses of the static libraries it is linked with
  (`license_file`). The staging build keeps them in `library-licenses`,
  because the libraries are not installed any more when an output is packaged.
