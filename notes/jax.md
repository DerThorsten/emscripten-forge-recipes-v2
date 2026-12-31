# jax

## Known issues

- Threads flavor, jax, jaxlib: build 3 works; one code path in XLA (`SchedClosure`) still starts a thread directly and would abort with no free worker (not reached by any test)

## Changes

- **jax** (`jaxlib`): bazel runs emcc with `EM_FROZEN_CACHE=0`. The emsdk
  Bazel toolchain sets `FROZEN_CACHE`, which forbids emcc to build a system
  library, and our `emscripten-core` ships none prebuilt (build 6): every
  side module failed to link ("FROZEN_CACHE is set, but cache file is
  missing: .../pic/libclang_rt.builtins.a"). The threads flavor passes
  `-pthread` as `--copt` / `--linkopt`: Bazel does not hand `EMCC_CFLAGS` to
  its actions, so that flavor would have been built without threads.
- **jax**: `--host_linkopt=-Wl,-rpath,$BUILD_PREFIX/lib`: on macOS the host
  tools of the build did not find `libzstd`. Built on a Mac (the linux
  runners need more than six hours).
  Build 2: the threads flavor of build 1 never ran. `jax` is noarch and
  built once, so its test ran once, with the default flavor (no threads).
  The threads flavor could not compute anything:
  - XLA starts its threads when the CPU client is created (the first
    computation): per core one compute and one dispatch thread, later one
    per core for the compiler and one for a warning. The pthread pool of
    pyjs is fixed (4) and the runtime aborted ("Thread tf_XLAEigen creation
    via pthread_create() failed"). Patch `jax-0001`: jax counts the free
    threads of the pool and sets `PJRT_NPROC`, the number of compute
    threads, to half of them, at most one per core (a set `PJRT_NPROC` is
    lowered if it does not fit). Patch `xla-0001`: one dispatch thread, the
    compiler works in the calling thread, no thread for the warning, and
    with `PJRT_NPROC=0` (no free thread, or jax first used outside the main
    thread) no thread at all: XLA then computes in the calling thread, as in
    the no threads flavor. Default pool of 4: 2 compute threads and the
    dispatch thread, 1 thread stays free.
  - Patch `xla-0001`: compiled functions are linked with `--shared-memory`
    and the features `atomics`, `bulk-memory` (every jit failed: "mismatch
    in shared state of memory") and define `_emscripten_tls_init`, which
    the loader of a runtime with threads calls in every module.
  - The tests are two runs in `jax`, one per python version, in the
    default pool of 4 threads, as in a kernel (XLA keeps 3, so the tests
    start one Python thread at a time). They name no
    flavor: CI has a job per flavor, each runs them with its own `jaxlib`.
    New tests: the threads XLA starts, async dispatch, a large
    operation running on 2 compute threads (half the time per element of a
    loop of small ones; no threads: the same time), jax from Python threads.
  Build 3 (build 2 was not uploaded): build 2 still aborted in a real kernel
  and hung on wasm64.
  - XLA has more pools than the two of the CPU client (`foreach` for large
    constants, compiler, ...), each starts one thread per core at its first
    use: "Thread tf_foreach creation via pthread_create() failed" in a
    kernel with 1 free thread (the test had 13 by then). Patch `xla-0001`:
    in the threads flavor only the two pools of the CPU client start
    threads, every other pool works in the calling thread; no thread for
    sorting a constant. The tests now keep all but 4 threads busy to the end
    and run what the notebook ran (`test_no_other_threads`).
  - wasm64, threads: a compiled function called from a thread of XLA
    trapped ("table index is out of bounds"). `dlsym` gives a function that
    is not in the function table a slot in the table of the calling thread
    and has the other threads repeat that; emscripten 7 writes the symbol
    index (an `int`) as a pointer, which on wasm64 is lost when the `int` is
    not 8 byte aligned, so the other threads never get the slot. Patch
    `xla-0001`: every compiled module has a table of its functions
    (`__xla_functions`), so they are in the module's own function table,
    which every thread fills when it loads the module. The emscripten bug is
    still there for other callers of `dlsym` on wasm64 with threads.
- **jax** (`jaxlib`, build 4): ships the licenses of the static libraries it
  is linked with (`license_file`).
