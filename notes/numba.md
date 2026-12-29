# numba

## Known issues

- Threads flavor, numba: build 2: the default number of threads is the reported core count, kept from the first parallel call; parallel mode works with scipy installed. Open: parallel code called from two Python threads at the same time. numba's threading layer here (workqueue) is not made for that, upstream too: it prints "Concurrent access has been detected" and aborts the runtime (seen with 8 threads; with 4 it went on with wrong results). Not run in a real kernel yet

## Upstream

- [ ] **numba**: parallel threading layer on emscripten with threads.
  `workqueue.c` ignores a failed `pthread_create` (the first parallel call
  then waits forever). `ir_utils.mk_range_block` / `mk_loop_header` use the
  64 bit range types for intp (breaks any 32 bit platform with parfors);
  `call_parallel_gufunc` only widens the range bounds (int64 bounds on a 32
  bit platform). `static_getitem` of a tuple ignores another integer type
  given in `locals` (any platform, serial code). Our patches:
  `numba/patches` 0011 to 0015.

## Changes

- **numba**: its own parallel mode (`parallel=True`, `prange`, the parallel
  ufunc target) works in the threaded flavor, with the `workqueue` threading
  layer and at most 4 threads by default. The old repo switched it off
  everywhere; that is now only the case without threads. What it needed
  (patch 0011): numba's code generator declares some C functions of the
  threading layer with other types than they have (`void` instead of a
  result, pointer-sized integers instead of `int`), which wasm refuses to
  link; the functions compiled code calls are exported from the workqueue
  module; the check "no parallel on 32 bit" is lifted for emscripten.
- **numba** (build 2), threads flavor:
  - By default as many threads as the runtime reports cores (2 in a kernel
    with its 4 threads; was `min(4, cores)`: the whole pool). No number of
    our own in numba: `NUMBA_NUM_THREADS` and the runtime's options decide.
  - With scipy installed the first `parallel=True` call waited forever
    (console: `could not load dynamic lib: .../scipy/linalg/_fblas...so`,
    `undefined symbol 'srotg_'`). numba imports `scipy.linalg` while it
    compiles and starts its threads in the middle of that; a new thread
    first loads all libraries of the program and failed at `_fblas` when the
    main thread went on meanwhile (with a pause after the start it works; a
    bug of the runtime, see "Known, not fixed yet"). `launch_threads` now
    waits until every thread ran a first, empty task.
  - `NUMBA_NUM_THREADS` above what the runtime has left waited forever (work
    was given to threads that did not exist): numba now uses the threads
    that did start and warns; with none it raises `RuntimeError`.
  - wasm32: a loop over an array inside `prange` (`out[i] = m[i].mean()`)
    failed with "Cannot cast range_iter_int64 to range_iter_int32":
    `ir_utils` used the 64 bit range types for intp (patch 0013).
  - New tests `test_threads.py` and `test_threads_more_than_free.py`, with
    scipy in the test environment and all but 4 threads kept busy.
- **numba** (build 3, only the tests changed): `test_threads.py` is in
  `test_numba.py` now (markers, `thread_pool`, `--pool 4 8/4`, scipy
  installed), and the tests set no number of threads. They say that the
  import and the compiler keep no thread, that the first parallel call
  starts a thread per core and keeps them (the iterations of a `prange`
  loop ran in exactly that many threads), that `set_num_threads` above it
  is a `ValueError`, and that Python threads get the rest and can call
  parallel code, one at a time. `test_threads_more_than_free.py`
  (`NUMBA_NUM_THREADS=64`): `RuntimeError` while Python has every thread,
  afterwards numba takes the whole pool and warns.
- **numba** (build 4), for umap-learn 0.6.1 (patches 0014, 0015):
  - wasm64 without threads: `n = a.shape[0]` with `n` declared `int32` in
    `locals` did not compile ("Storing i64 to ptr of i32"; upstream too, but
    only in serial code; pynndescent has it in parallel code, which is
    compiled as serial code here).
  - wasm32, threads flavor: `prange` over 64 bit bounds did not compile
    ("invalid cast opcode for cast from 'i64' to 'i32'").
  - without threads `get_num_threads()` and `set_num_threads(1)` raised "the
    runtime has no thread left"; the number of threads is 1 there.
