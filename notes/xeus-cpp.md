# xeus-cpp

## Known issues

- **A lambda written directly as a template argument in a top-level statement
  of a cell can stop the kernel** ("memory access out of bounds"; both
  flavors; open). The compiler in the kernel crashes in name mangling;
  whether it does depends on unrelated text. Works: the lambda in a variable
  first, or the code inside a function. The recipe's thread test still has
  one such cell.
- **Rebuild xeus-cpp when `emscripten-core` or `clangdev-static` changes**:
  its headers are copied from both at build time.
- **xeus links with `EXIT_RUNTIME=1`**; xeus-cpp keeps the runtime alive
  itself. Not checked: whether other threaded xeus kernels need the same.
- **Not checked:** the wasm64 threads kernel and the no-threads kernels in a
  real JupyterLite site (recipe tests only).
- **`bin/emnm` of the compiler package is a broken symlink** (open).

## Changes

- **xeus-cpp**: a real test. `xeus_test_xcpp.cpp` runs as five cells in the
  kernel, in node and in a browser (`xeus-tester --shim split-cells`): the
  standard library, a function and a value kept between cells, an exception
  thrown and caught in a cell, the pointer size of the platform. The old
  recipe only checked that files exist. `generic-testing` added. Not built
  with threads (`skip`), see "Known, not fixed yet".
- **xeus-cpp** (build 2), both flavors: the kernel exports the functions of
  compiler-rt (`-Wl,--export-if-defined=` for every `__` function of
  `libclang_rt.builtins.a`). A cell is linked without compiler-rt and
  emscripten builds it with hidden visibility, so a cell that used a 128-bit
  `long double` or `__int128` stopped the kernel ("cannot resolve symbol
  __trunctfdf2", `__floatditf`): `std::this_thread::sleep_for` did.
  `xeus_test_xcpp.cpp` has a cell for it.
- **xeus-cpp** (build 2): built with threads too (`skip` removed). With
  threads: clang gets `-pthread -D__EMSCRIPTEN_SHARED_MEMORY__=1` for every
  cell (kernel.json), `crtbegin-mt.o` is in the kernel's file system
  (`embuilder build crtbegin-mt --pic`, `--preload-file`), and there are 4
  workers, or `pthreadPoolSize` of them, as in xeus-python
  (`-sPTHREAD_POOL_SIZE_STRICT=2`: one thread more at the same time is a
  `std::system_error`, not a deadlock). New test `xeus_test_threads.cpp`,
  only run with threads: threads of a later cell run a function of an
  earlier one, `std::async` on a value of an earlier cell, a mutex,
  `thread_local`, a thread started by a top-level statement of the cell that
  defines its function, five threads at once, a thread that writes to
  `std::cout`, `std::thread::hardware_concurrency()` is 2 (half the workers,
  **emscripten-core** build 16), a thread that sleeps. Three more things
  only the kernel with threads gets:
  the workers of threads are started from the kernel's own source (a kernel
  is loaded from a blob and has no URL; the same replacement in `xcpp.js` as
  in xeus-python); `keep_runtime.js` (`--post-js`) keeps emscripten's runtime
  alive: xeus links kernels with `EXIT_RUNTIME=1`, and the first message of
  a thread that reached the kernel's event loop (a detached thread that
  ended, every `std::async`) ended the program, so the next cell crashed
  ("function signature mismatch", "null function") or hung; new patch
  `thread-output` (`xbuffer.hpp`): only the kernel's thread publishes
  output, what another thread writes stays in the buffer until then (it was
  lost before). Limits: the output of a thread appears when the kernel's
  thread flushes, at the latest at the end of the running cell, for a thread
  that outlives its cell with the next cell; a cell is compiled while all
  running threads load its module, so a thread that never waits (a busy loop
  without a lock, sleep or output) holds up the next cell until it ends;
  values and functions of cells are shared by all threads like any global.
- **xeus-cpp**: ships the licenses of the static and header-only libraries it
  is built with (`license_file`).
