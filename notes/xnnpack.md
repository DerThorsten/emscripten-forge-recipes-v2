# xnnpack

## Upstream

- [ ] **pthreadpool**: threads on emscripten in the CMake build (always the
  single-threaded `shim.c`); a failed `pthread_create` is ignored, the pool
  then waits forever. Our patch: `xnnpack/patches/0001`.

## Changes

- **xnnpack** (`xnnpack-static`): real threads in the threads flavor.
  - Its thread pool, pthreadpool, always takes a single-threaded version on
    emscripten. The patch adds an option for the real one, and the pool goes
    on with the threads that could be started.
  - pthreadpool is a source of the recipe and FXdiv our package `fxdiv`;
    before, cmake downloaded both during the build.
  - Without the half precision kernels (`WASMRELAXEDSIMDFP16`): no engine has
    these instructions switched on, and a module with one does not load.
  - `XNNPACKConfig.cmake` also names pthreadpool and cpuinfo, without which
    nothing links.
  - The test was a shared library that never ran. Now a program computes a
    matrix product serial and with pools of 4 to 1 threads.
- **xnnpack**: installs its license and pthreadpool's into
  `share/licenses/xnnpack-static`, so that packages linked with it can ship
  them.
