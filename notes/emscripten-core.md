# emscripten-core

## Upstream

- [ ] **emscripten**: threads with dynamic linking (a needed library is shared
  by all threads, a thread can load one, table slots, workers of joined and
  detached threads). Our patches: `emscripten-core/patches` 0007, 0009 to 0015.
- [ ] **emscripten**: `pthread_create` leaks the block of the new thread
  (struct, TLS, stack) when `__pthread_create_js` fails, e.g. with `EAGAIN`
  and `-sPTHREAD_POOL_SIZE_STRICT=2`
  (`system/lib/pthread/pthread_create.c`, still so on `main`, 2026-12-27).
  A fix on its own, with a test that runs in node. Our patch:
  `emscripten-core/patches` 0021.
- [ ] **emscripten**: a call that is run from the system queue cannot wait
  for a thread that needs the same thread (recursion guard in
  `emscripten_proxy_execute_queue`). Only matters together with our
  synchronous `_emscripten_dlsync_threads` (patch 0009): goes upstream with
  it, if at all. Our patch: `emscripten-core/patches` 0022.

## Changes

- **emscripten-core**: patch `0005` (LLVM profile runtime) dropped, emscripten
  7.0.5 already ships `libclang_rt.profile` separately; patch `0001` rebased.
- **emscripten-core** (build 4), patch `0009`: when a thread loads a library
  or looks up a function, the main thread catches up at once. Upstream does
  that part only in the main thread's event loop; a main thread that runs
  Python and waits for the thread never gets there (numpy's thread tests hung
  in the first test).
- **emscripten-core** (build 5), patch `0010`: a thread that is never joined
  gave its worker back only through a message read in the main thread's
  event loop, so the pool ran dry after as many such threads as the pool is
  large. The main thread now takes those workers back when the pool is empty.
- **emscripten-core** (build 6): the C libraries that emsdk ships prebuilt
  (`libc*.a`) are deleted from the package. They are built before our
  patches are applied, so they never had the changes of `0002`, `0009` and
  `0010` to the C sources (a threaded program that is not `-fPIC` failed to
  link: `undefined symbol: _emscripten_thread_is_gone`). emcc builds the
  ones a build needs from the patched sources, as it always did for the
  `-fPIC` ones.
- **emscripten-core** (build 7), patch `0009` again: the main thread also
  answers a thread's library sync right away. It did the work at once since
  build 4 but answered from a promise callback, which a main thread that
  waits (in `join`, for the GIL) never runs: the first import of an
  extension module inside a thread hung. **pyjs** (build 7) and
  **xeus-python** (build 5) are rebuilt with it, and both test it (a thread
  is the first to use `python-cjkcodecs`).
- **emscripten-core** (build 8), patch `0011`: a thread's own function table
  entries (libffi closures, so every ctypes callback, and `addFunction`) are
  kept apart from the ones the dynamic linker adds. Every thread has its own
  table, and the linker assumes they are all equal: a library is put at the
  table position of the thread that loads it first. A thread with ctypes
  callbacks that imported numpy after the main thread did ended the kernel
  with `function signature mismatch`. Now every thread reserves 64k entries
  for its own use at the same position right after start, and the linker
  never reuses an entry a thread freed. Libraries are still loaded on demand
  (nothing is preloaded). Limit: a thread with more than 64k callbacks alive
  at the same time falls back to the old behaviour. **pyjs** (build 8) and
  **xeus-python** (build 7) are rebuilt with it; xeus-python tests it (with
  numpy; the same test with `python-cjkcodecs` did not fail before the fix).
- **emscripten-core** (build 9), patch `0012`: a thread can load a library
  that another library needs. Such a library has no handle with its bytes in
  shared memory; the main thread reads the file with the JS file system, a
  thread has none and went on to fetch the path as a URL (`need to see wasm
  magic number`, or `Invalid URL` in the lite kernel). Only threads that
  existed before the main thread loaded the library were hit, so the workers
  of the pool. Seen with scipy (`scipy/linalg/_fblas` needs `libopenblas.so`)
  and with `ctypes.CDLL("libxml2.so")` in a thread. A thread now reads the
  file in C, whose system calls go to the main thread. **pyjs** (build 9) and
  **xeus-python** (build 8) are rebuilt with it. Checked with scipy's test
  suite (`fft/tests/test_multithreading.py` ended the runtime before); the
  small tests added to pyjs and openblas pass with and without the patch in
  the recipe test runner, so they do not prove it.
- **emscripten-core** (build 10): ships a config file
  (`opt/emsdk/upstream/emscripten/.emscripten`) that names its own clang and
  binaryen. Without one emcc takes the first `clang` on PATH, and another
  package can replace `bin/clang` (clang of conda-forge, needed by its R on
  macOS): R packages were then compiled with clang 23 instead of 24.
- **emscripten-core** (build 12): a thread joined by another thread gave its
  worker back only in the event loop of the main thread (patch 0013, the
  same problem patch 0010 solved for detached threads). Patch 0010 now
  counts what it took back per thread, not per worker.
- **emscripten-core** (build 13, patch 0014): a program that sets
  `Module.pthreadEntryPromising` gets its threads started through
  `WebAssembly.promising` where the browser has JSPI, so a thread can
  suspend and its worker's event loop runs meanwhile. Nothing changes for
  other programs (R). **pyjs** (build 12, `threads2` at f835f47) uses it:
  JavaScript works in every Python thread, and with JSPI a thread can wait
  for promises (`pyjs.run_sync`, `await js.fetch(...)` in `asyncio.run`).
  **xeus-python** (build 11): a test cell for both. pyjs build 13
  (`threads2` at d25444d, xeus-python build 12): awaiting a promise in a
  thread without JSPI raises instead of waiting forever; the test also runs
  a thread with JSPI switched off. pyjs build 14 (`threads2` at 4bed891,
  xeus-python build 13): a `JSException` raised in a thread and caught in
  another one (the result of a thread pool) broke IPython's traceback.
- **emscripten-core** (build 14, patch 0015): a library that is only loaded
  because another library needs it had no dlopen record, so every thread
  loaded its own copy of it (own data, constructors run again, functions at
  another place in the table). Seen with pytorch: operations on torch's
  thread pool failed or stopped the page (`function signature mismatch`).
  Such a library now gets a record like one opened with dlopen. Takes effect
  in programs linked with this build, so these are rebuilt: **pyjs**
  (build 15; its smoke test checks that a needed library, libz.so, has one
  copy for all threads), **xeus-python** (build 14), **r-base** (4.6.2
  build 2, 4.5.3 build 7), **xeus-r** (build 4). **pytorch**: `test_threads`
  runs `arange` and `linspace` on the pool, which fail without the patch.
- **emscripten-core** build 15, **emscripten_emscripten-wasm64** build 4:
  the wasm64 compiler no longer passes `-DCMAKE_C_FLAGS=-m64` in
  `CMAKE_ARGS`. With it cmake ignored `CFLAGS` on wasm64 only, and a recipe
  that set `CMAKE_C_FLAGS` itself lost the `-m64` that tells the toolchain
  file the pointer size (cmr, jxrlib, libgit2). The toolchain file now also
  reads `EMCC_CFLAGS` (patch 0016). Recipes that pass
  `-DCMAKE_C_FLAGS="${CFLAGS}"` for this keep working.
- **emscripten-core** build 16, patch `0017`: a library loaded (dlopen) while
  threads run did not reach a thread that was created at the address of an
  earlier, joined thread (usually the next thread on that worker). The first
  call into the library trapped there with "table index is out of bounds";
  with python the thread holds the GIL then and everything hangs. Cause:
  `PThread.finishedThreads`, the set of threads left out when a library is
  loaded, kept the address of a thread that the main thread had joined before
  it read the thread's "finished" message. The set is removed: a finished
  thread refuses the request by itself. Found by the thread audit (a first
  thread runs and is joined, a second waits, `import markupsafe`, the second
  calls it). Only the JavaScript of a main module changes: packages need no
  rebuild, main modules built with threads must be linked again.
- **emscripten-core** build 16, patch `0019` (libc, `dynlink.c`): a thread
  that starts while the main thread loads a library could end up with a
  library it cannot use ("undefined symbol" / "cannot resolve symbol", then
  a hang). A starting thread loads all libraries of the program; while it
  waited for the main thread to read the file of a library that another one
  needs, it also ran the main thread's request to load the new library, which
  went through the same list a second time and took the half loaded library
  for loaded. The second call now returns at once. Found with numba (it
  starts its threads without waiting for them while scipy.linalg is being
  imported) and reproduced with two small libraries in pyjs's tests; not
  checked with numba itself, whose recipe keeps its workaround
  (`launch_threads` waits for every thread) until that is done.
- **emscripten-core** build 16, patch `0020`: `dlsym` of a function that has
  no slot in the function table yet adds one and records which symbol it
  was, so that the other threads add the same slot. The index is an `int` in
  C, but JavaScript wrote it as a pointer; with wasm64 that write is 8 bytes
  wide and is dropped when the address is not a multiple of 8. Nothing was
  recorded then, the tables of the other threads were one slot short and a
  call through such a pointer trapped there ("table index is out of bounds").
  Found with jax (wasm64, threads). Written as `i32` now. wasm64 only.
- **emscripten-core** build 16, patch `0018`: with a fixed pool of workers
  (`-sPTHREAD_POOL_SIZE=...` and `-sPTHREAD_POOL_SIZE_STRICT=2`, as pyjs,
  xeus-python, r-base and xeus-r are linked) the number of cores
  (`sysconf(_SC_NPROCESSORS_ONLN)`: `os.cpu_count()`,
  `std::thread::hardware_concurrency`, ...) is half of the pool, at most the
  real number of cores and at least 1: 2 with the default pool of 4. Before,
  it was the number of cores of the machine, and libraries that start one
  thread per core (numexpr, scipy.fft, HiGHS, torch) asked for more threads
  than the pool has. The Module option `numLogicalCores` sets another number.
  Not covered: JavaScript that reads `navigator.hardwareConcurrency` itself,
  and our `psutil` (`cpu_count()` is the smaller of the machine's cores and
  the whole pool: 4 with the default pool; it should return `os.cpu_count()`
  once the main modules are linked with this compiler).
- **emscripten-core** build 17, patch `0021` (libc, `pthread_create.c`): a
  thread that cannot start gives its memory back. `pthread_create` allocates
  one block for the thread (struct, TLS, stack) before it asks for a worker;
  when there is none (`EAGAIN`, the fixed pool is in use) the block was never
  freed. In python each `RuntimeError: can't start new thread` cost 32 MiB
  (the stack of a thread is `-sSTACK_SIZE` of the main module, 32 MiB in
  pyjs), about 120 of them used up the memory. Upstream has the same leak.
  Found while writing thread tests: every `thread_pool.free()` of pytester
  starts threads until one fails.
- **emscripten-core** build 17, patch `0022` (libc `proxying.c`,
  `dynlink.c`; `libpthread.js`): a library loaded in a thread while other
  threads exist no longer waits forever when it needs another library. The
  main thread makes the other threads load the library and waits for each;
  such a thread asks the main thread to find and read the needed library
  (system calls run there, patches 0012 and 0015), and the main thread, busy
  with the request of the loading thread, did not answer. It now runs the
  calls that reach it while it waits for a thread to catch up. Seen with
  `import scipy.linalg` / `import scipy.fft` in a Python thread while two
  threads wait (libopenblas.so is needed); numpy, numexpr and pandas alone
  were not affected. A consequence of our patch 0009, not an upstream bug.
  Both patches have a test in the recipe (two C programs run in node).
