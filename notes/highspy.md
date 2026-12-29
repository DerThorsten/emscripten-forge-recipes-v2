# highspy

## Known issues

- Threads flavor, highspy: 1.16.1 build 1: HiGHS's own default, a worker per two reported cores with the caller as one (no thread in a kernel; 1 kept with 4 cores, per Python thread that solves, given back when that thread ends or by `Highs.resetGlobalScheduler(True)`). Option `threads` above what is free: no abort any more, but no solve either (model status `kNotset`), and the scheduler holds every free thread until `resetGlobalScheduler`

## Changes

- **highspy** (build 1): its HiGHS is built with
  `-DHIGHS_NO_DEFAULT_THREADS=ON`, as the `highs` recipe is. In the threads
  flavor the first solve started a thread per two cores and kept them for
  good (`initialize_scheduler` with `available_core_count()`,
  `HighsTaskExecutor` never joins), so no Python thread could start in a
  kernel afterwards. One thread now unless the `threads` option asks for
  more. New test with 4 free threads (LP, MIP, then 4 Python threads).
- **highspy** (1.16.1 build 1): `-DHIGHS_NO_DEFAULT_THREADS=ON` removed, the
  cause fixed instead. Asking for more threads than the pool has left (option
  `threads`) ended the program: the constructor of `HighsTaskExecutor` threw
  with its started `std::thread`s unjoined (`std::terminate`). Patch `0003`:
  the threads are started first and wait; the scheduler gets the size of
  those that started. The default is HiGHS's own again, a worker per two
  cores the runtime reports with the caller as one of them: no thread in a
  kernel (2 cores), 1 with 4 cores. HiGHS still does not solve with another
  number of threads than the option says (model status `kNotset`), and its
  scheduler keeps what it took until `Highs.resetGlobalScheduler(True)`.
  Every Python thread that solves has a scheduler of its own, given back
  when the thread ends. One test file (`thread_pool`, also with 8 threads
  and 4 cores) replaces the two. The `highs` recipe (C++ library and
  program) still has the option.
