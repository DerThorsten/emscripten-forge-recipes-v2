# pytorch

## Known issues

- Threads flavor, pytorch, libtorch: build 5: both pools sized by the reported cores; in a kernel 1 thread kept after the first parallel operation, 2 more after the first `jit.fork`, none by `torch.compile`; one Python thread fits next to it

## Upstream

- [ ] **pytorch**: inductor modules for a Python with threads.
  `c10::ThreadPool` ends the program when a thread cannot be started in its
  constructor (the started ones are not joined); inductor writes OpenMP
  loops although `cpp_builder` passes no `-fopenmp` on emscripten; inductor
  should compile in the calling thread on emscripten (`compile_threads`).

## Changes

- **pytorch**: `python` in host of the shared build step (as for graphviz;
  `libtorch` is therefore built once per Python too).
- **pytorch**: uses threads in the threaded flavor. The source needed no
  change for that (its own thread pool is built either way); new is a patch
  that limits the default number of threads to 4 on emscripten (threads are
  web workers from a small pool; the default was the number of cores), and
  a test that runs with the pool (`test_threads`).
- **pytorch** (build 3): no `torch.compile` with Python 3.15. torch itself
  raises "torch.compile is not supported on Python 3.15+" (dynamo does not
  know the new bytecode), so `test_inductor_forward_and_backward` is skipped
  there; it still runs with Python 3.14. Only the test changed; build 3
  because the Python 3.15 build 2 was already installed for a test (stale
  package cache).
- **pytorch**, **libtorch** (build 4), threads flavor: torch fits into the
  thread pool of the runtime (4 threads in a kernel in the browser, fixed).
  Before, both of its pools wanted 4 threads: TorchScript's `fork` after a
  parallel operation ended the kernel (`Aborted()`), as did
  `torch.set_num_threads(8)`; the other way round the first operation raised
  "thread constructor failed". The cause: `c10::ThreadPool` starts its
  threads in its constructor; when one cannot be started the exception leaves
  the threads that did start unjoined, which ends the program. Patch 0001
  (replaces the old one): 2 intra-op threads by default (one thread of the
  runtime plus the calling one) and 1 inter-op thread; a pool takes the
  threads it gets and warns ("A thread pool of torch has 3 of 7 threads");
  a pool without a thread runs its task in the calling thread (so
  TorchScript's `fork` also works without threads). Patch 0003:
  `torch.compile` writes no OpenMP loops on emscripten (for a big tensor it
  did when torch had more than one thread: "use of undeclared identifier
  'omp_get_thread_num'"). New tests `test_threads.py` and
  `test_threads_more_than_free.py`: they keep all but 4 threads of the test
  runtime (16) busy first, which is why the old test did not see any of this.
  Build 5, no thread numbers of our own: both pools have upstream's default,
  the number of cores the runtime reports (was 2 and 1). Counted for the 2
  cores of a kernel with 4 threads: the intra-op pool keeps 1 thread (the
  calling thread is the second), the inter-op pool 2 (its caller only
  waits), together cores * 2 - 1 = 3, always one less than the pool, so one
  Python thread still starts. The inter-op pool is only made by the first
  `torch.jit.fork` (or `at::launch`); without it torch keeps 1 thread.
  `OMP_NUM_THREADS`, `set_num_threads` and `set_num_interop_threads` work as
  upstream. New patch 0004: `torch.compile` compiles in the calling thread
  (`compile_threads` 1, as upstream has it for win32). It started a Python
  thread pool with one thread per core, and each compile thread stayed for
  good: that was the third thread torch held in a kernel after
  `torch.compile`, next to the two pools. The compiler is also a library
  in the process here, not made for two calls at once. The tests say 2
  threads per pool themselves (their runtime reports up to 8 cores);
  `test_threads_more_than_free.py` runs with the defaults.
- **pytorch**, **libtorch** (build 6, only the tests changed): the thread
  tests are in `test_pytorch.py` (markers, `thread_pool`, `--pool 4 8/4`)
  and set no number of threads. They say what torch keeps: nothing at
  import, cores - 1 after the first parallel operation, cores more after the
  first `torch.jit.fork`, nothing more after `torch.compile` (3 of 4 threads
  in a kernel, 7 of 8 with 4 cores; one Python thread fits), and that one
  call on a large tensor is faster than the same work in pieces too small to
  split. `test_threads_more_than_free.py` asks for more threads than the
  pool has (`set_num_threads`, `set_num_interop_threads`).
- **pytorch**, **libtorch** (build 7): ship the licenses of the static
  libraries they are linked with (`license_file`). The outputs do not have
  the host environment of the shared build step, so `build.sh` saves the
  licenses in `library-licenses` and each output copies them back (not part
  of its files).
