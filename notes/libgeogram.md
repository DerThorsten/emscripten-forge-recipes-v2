# libgeogram

## Upstream

- [ ] **BrunoLevy/geogram**: `PThreadManager::run_concurrent_threads`
  (`src/lib/geogram/basic/process_unix.cpp`) ignores `max_threads` (a
  `TODO` there) and the result of `pthread_create`, and joins every
  `pthread_t`, also the ones never started. Our patch `0006` is of a kind
  they could take.

## Changes

- **libgeogram** (build 1), threads flavor: geogram started one pthread per
  task, not per core: `parallel()` with 2, 4 and 8 functions (Hilbert sort,
  kd-tree) starts 8 threads at once whatever the number of cores. It did not
  look at the result of `pthread_create` and joined all 8. With the pool of 4
  of a kernel the last 4 fail with `EAGAIN`, and the join of a thread that
  was never started ended in `std::terminate` (seen in the test of
  **geogram**; build 0 was tested when pytester still had a pool of 16,
  enough for the 8). Patch
  `0006-pthread-manager-thread-limit-and-failed-create.patch`: at most as
  many pthreads as reported cores take the tasks from a queue (what
  geogram's OpenMP and TBB managers do); a pthread that cannot be started is
  left out, and with none the calling thread runs the tasks. geogram keeps no
  thread: all are joined before a call returns. The test program checks that
  8 tasks run in threads, in no more than there are cores. It cannot test a
  thread that does not start: node starts as many as are asked for, also
  with `-sPTHREAD_POOL_SIZE_STRICT=2`. The test of **geogram** does, in the
  browser (1 and 0 threads left).
