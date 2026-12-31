# pyjs

## Changes

- **pyjs** (7.0.0, from the old repo's `emscripten-6x` branch): `python` and
  `python-dev` in host instead of `libpython-static` alone. Without `python`
  the recipe was built for one Python only and nothing pinned the packages to
  it (`emforge verify` found that). The sqlite, openssl and lzma static
  libraries are no longer host requirements: here they are in the side
  modules of `python-sqlite3` / `python-ssl` / `python-lzma`.
- **pyjs**: patch `0001` links the system `libexpat.a` / `libmpdec.a`
  (Python no longer ships its own copies); patch `0002` copies bytes out of
  shared memory before decoding them (a `TextDecoder` refuses a view of
  shared memory, so the threaded runtime failed on the first string).
- **pyjs** (build 3, threaded flavor): Python threads run in the browser,
  without a change to the pyjs repo. `build_all.sh` links a pool of 4 workers
  (`-sPTHREAD_POOL_SIZE=4`) and rewrites one line of the threaded
  `pyjs_runtime_browser.mjs` so the thread workers are started from that
  module (emscripten does not know its own script inside an ES module). The
  smoke test starts a thread and a thread pool.
- **pyjs** (build 5): built from the branch `threads2` of `DerThorsten/pyjs`
  at a fixed commit instead of the 7.0.0 tarball plus patches (the thread
  support is not released). The GIL is released while Python is idle, threads
  have their own asyncio loop (`asyncio.run` in a thread works), `time.sleep`
  in a thread is the real sleep. The pool is `PTHREAD_POOL_SIZE_STRICT=2`:
  more threads at the same time than the pool has workers is an error
  ("can't start new thread"), not a hang.
- **pyjs** (build 6): no JSPI in the threaded runtime (`pyjs.can_run_sync()`
  is False). Python calls go through emscripten's JS trampoline there, so a
  Python stack cannot be suspended; trying it aborted the page.
- **pyjs** (build 6): a pool of 4 thread workers instead of "cores + 4", or
  as many as whoever creates the runtime asks for:
  `initialize({moduleOptions: {pthreadPoolSize: 16}})`.
- **pyjs** (build 11, `threads2` at 10c197b): no longer switches JSPI off
  with threads. **xeus-python** (build 10): a test cell that needs
  `pyjs.run_sync`, in both flavors, wherever the runtime has JSPI.
- **pyjs** 7.1.0: built from `threads2` with 7.1.0 merged in (commit
  8f144a6). From 6x: `patch` in build (the WebGPU port is patched at
  configure time; configure downloads it), the port's files under
  `share/pyjs/emdawnwebgpu` belong to libpyjs-static.
- **pyjs** 7.1.0 build 1: `threads2` at 4ec48c7, with three fixes the new
  thread tests found (JSPI off reaches thread workers, WebGPU wait as first
  JavaScript use in a thread, asyncio's default executor stays in the pool).
  The patch for libexpat / libmpdec in `lib/` is gone: pyjs looks there itself.
- **pyjs** 7.1.0 build 2, **xeus-python** build 15: linked again with
  emscripten-core build 16 (needs that build on the channel). pyjs is at
  21b5d9a of its branch `threads-reused-worker` (threads2 plus tests for the
  compiler fixes). The smoke test of pyjs-dev now also checks, in the
  threads flavor, that the runtime has the fixes: no `finishedThreads`
  (0017), `os.cpu_count()` is half of the pool in the main thread and in a
  thread (0018), and a library is loaded while threads start that still load
  a library which needs another one (0019; two tiny wasm32 libraries inside
  the test file).
- **pyjs** 7.1.0 build 3: linked again with emscripten-core build 17, nothing
  else changed. The smoke test of pyjs-dev checks both fixes in the threads
  flavor: 200 thread starts that fail with every worker in use do not grow
  the memory (0021), and a library that needs another one is loaded in a
  thread while two threads wait (0022). The other main modules with threads
  are not linked again yet, see `KNOWN_ISSUES.md`.
- **pyjs** 7.1.0 build 4: `libpyjs-static` installs its license into
  `share/licenses/libpyjs-static`; `pyjs-runtime` and `pyjs` ship the
  licenses of the static libraries (`license_file`). `build_all.sh` saves
  these for the outputs, which do not see its host environment.
