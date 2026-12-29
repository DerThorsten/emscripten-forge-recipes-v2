# Known issues and limits

State of 2026-12-24, channel `emscripten-forge/7x-experimental` (emscripten
7.0.5). This file lists what does not work, works only within limits, or was
never checked, as far as it is not about one recipe. That is in
`notes/<recipe>.md`, together with what was changed and what should go upstream
(all open upstream points: `grep -rn -- "- \[ \]" notes`).

Each item says where it stands: **open** (nobody works on it), **in a pull
request** (fix written, not on the channel yet), **by design** (a limit we
decided to keep), **not checked**.

## Threads: how the runtime works

- **Fixed pool of 4 thread workers** (by design). A kernel or pyjs runtime
  creates its web workers at start; a thread cannot be started in a worker
  that is created only then. More threads than free workers:
  `RuntimeError: can't start new thread` in Python, `std::system_error` in
  C++. The size is the Module option `pthreadPoolSize`. We do not raise the
  default: packages have to fit into 4.
- **`os.cpu_count()` is half the pool** (2 by default), capped by the real
  cores, with compiler build 16 (by design). Module option `numLogicalCores`
  overrides it; it is fixed at start. Not covered: JavaScript that reads
  `navigator.hardwareConcurrency` itself.
- **A JupyterLite site cannot set `pthreadPoolSize` or `numLogicalCores`**
  (open): jupyterlite-xeus has no setting for Module options.
- **The page must be cross-origin isolated** (COOP / COEP headers, or a
  service worker such as coi-serviceworker on GitHub Pages).
- **Libraries keep their workers.** A library that started 2 threads holds 2
  of the 4 workers for the rest of the session. Two such libraries fill the
  pool. jax keeps 3 (2 compute, 1 dispatch): one Python thread fits next to it.
- **A thread starting a thread** while the main thread blocks in `join()` of
  the starting thread: works with free workers in the pool (numexpr's test,
  wasm32, Chromium; it was listed here as not working). Not checked: wasm64.
- **Waiting for a JavaScript promise in a thread** (`pyjs.run_sync`, `await`
  in `asyncio.run`) needs JSPI in the browser; without it both raise
  `RuntimeError`.
- **A JavaScript object belongs to the thread that made it**; used in another
  thread it raises `RuntimeError`. `js.globalThis` in a thread is that
  worker's scope (no `document`).
- **A ctypes or cffi callback only works in the thread that made it** (open);
  called in another thread it ends the kernel (cffi: `ffi.callback` passed
  to `qsort`, "table index is out of bounds"; the skipped test in cffi's
  recipe shows it). Cause not confirmed; both go through libffi, which
  probably adds the function to the table of the calling thread only.
  Everything else of cffi works in and across threads.
- **A blocked page main thread blocks some browser APIs of the workers**
  (seen: `navigator.gpu.requestAdapter()` in Chromium never settles while
  the main thread waits in `join()`).
- **JupyterLite "Run All Cells"** sometimes loses output of a cell that
  started a thread (open, cause not found). Cell by cell everything is shown.
- **Every link with `-pthread` prints three warnings** from our
  `emscripten-core` patches 0010 and 0014 (open); with `-Werror` on the link
  line the link fails in the threads flavor only.
- **A thread start that fails loses 32 MiB for good** (compiler build 17,
  patch 0021; fixed in a main module once it is linked again, see below).
  The stack of the thread that did not start was not given back: measured
  on wasm32, 10 failed starts leave 320 MiB less, and after about 120
  nothing can be allocated any more (`MemoryError`, of 4 GiB). Until a main
  module is linked again: `thread_pool.free()` of pytester ends with one
  failed start per call, so a test file can call it about 100 times per
  runtime; found with the tests of scipy. A thread that runs costs the same
  and gives it back.
- **The dynamic linker relies on every thread adding table entries in the
  same order** (emscripten's design). Four ways that broke are fixed in
  compiler build 16 (stale finished-thread list, thread start while a library
  loads, `dlsym` on wasm64, and patch 0011 before); others are not known.
- **A library loaded in a Python thread while another thread exists waits
  forever, when it needs another library** (compiler
  build 17, patch 0022; fixed in a main module once it is linked again, see
  below). Seen in pytester's worker mode, where libraries are loaded at
  import: two Python threads that only wait, a third does `import
  scipy.linalg` or `import scipy.fft` (libopenblas.so is needed): no end,
  and `join(45)` in the main thread does not come back either. The same
  with the idle threads of numexpr instead of the two Python threads.
  numpy, numexpr and pandas alone need no other library and load; `import
  pyarrow` (and pandas when it imports pyarrow) did not end either. On the
  main thread the same imports work, and so does a first import in a thread
  while no other thread exists. In the two preloaded modes nothing is
  loaded at import, so nothing waits. A kernel is hit when code in a thread
  imports such a module for the first time (a lazy import in a worker of a
  `ThreadPoolExecutor`) after a library started its threads. Cause: the
  waiting threads ask the main thread for the needed library while it is
  busy with the request of the loading thread. Not checked with the fix:
  wasm64, pandas with pyarrow (libarrow.so), a real kernel.
- **A Python thread has a stack of 32 MiB** (open, a decision): emscripten
  gives a thread the stack size of the main module (`-sSTACK_SIZE=32mb` in
  pyjs; not looked up for the kernels) unless
  `-sDEFAULT_PTHREAD_STACK_SIZE` says otherwise, and CPython asks for no
  size of its own (`threading.stack_size()` is 0). Four running threads
  hold 128 MiB of the 4 GiB a wasm32 runtime can address. Native CPython
  threads have 8 MiB on Linux; `threading.stack_size(n)` changes it per
  program.

## Threads: what is relinked with compiler build 16

The fixes of build 16 live in the main module, so only main modules need a
relink; side-module packages do not.

- **Relinked and on the channel:** pyjs 7.1.0 build 2, xeus-python build 15,
  psutil build 2, xeus-cpp build 2 (all variants).
- **Relinked, on the channel once `main` has built them:** xeus-r 1.0.0
  build 1, xeus-octave build 5, xeus-lua build 1, xeus-sqlite build 1,
  xeus-nelson build 2, xeus-ocaml build 2, xeus-singular build 2,
  xeus-lfortran build 1, xeus-haskell-mhs build 1, xeus-pywrap build 1,
  r-main build 1; r-base 4.6.2 build 3 and 4.5.3 build 8, octave build 4
  (pull requests 80 and 87; their main modules are the command line
  programs `lib/R/bin/exec/R`, which runs the tests of the R packages in
  node, and `octave-cli`; the kernels link their own). Each has a test that
  fails on a program linked with an older compiler.
- **Not relinked (open):** xeus-r 0.11.2 for R 4.5 (build 4 stays on the
  channel, the recipe is 1.0.0 for R 4.6 only) and the test program in
  libgdal-core-tests. They still have the three thread bugs.
- **xeus-r has a pool of 8 workers by default**, the other kernels 4, so it
  reports 4 cores (seen in a real kernel with build 1; build 0 reported the
  10 cores of the machine).
- **Nothing to relink:** clangd and the terminal tools (coreutils, grep, vim,
  lua, perl, lfortran, llvm-tools, ...). They are not main modules, so they
  never had the three bugs, and none has a fixed pool of workers, so the
  core count of build 16 does not apply: they report the real core count
  (clangd has a pool of 8 that can grow).
- **How to tell:** a threads main module linked before build 16 has
  `PThread.finishedThreads.add` in its `.js` file; one with a fixed pool
  linked with build 16 has `PThread.numLogicalCores`.
- **A kernel that is not relinked can trap** with `table index is out of
  bounds` when a library is loaded after a thread was joined. It depends on
  heap layout and was seen once on the jax demo, never reproduced by timing.

## Threads: what is relinked with compiler build 17

Build 17 (patches 0021 and 0022: a failed thread start keeps no memory, a
library that needs another one loaded in a thread) lives in the main module
too: code of emscripten's C library and its JavaScript. Side-module packages
need no rebuild.

- **Relinked:** pyjs 7.1.0 build 3, xeus-python build 16, xeus-cpp 3,
  xeus-r 2, xeus-octave 6, xeus-lua 2, xeus-sqlite 2, xeus-nelson 3,
  xeus-ocaml 3, xeus-singular 3, xeus-lfortran 2, xeus-haskell-mhs 2,
  xeus-pywrap 2, r-main 2, r-base 4.6.2 build 4 and 4.5.3 build 9, octave 5.
  Older builds have both bugs.
- **How to tell:** a threads main module linked with build 17 has
  `_emscripten_proxy_serve_while_task_waits` in its `.js` file (seen in
  pyjs, which exports every function; not checked for the kernels).

## Threads: packages

How a package uses threads is in `notes/<recipe>.md`, under "Known issues"
(`grep -rn "Threads flavor" notes`). Checked on 2026-12-24 in a real
JupyterLite kernel, wasm32, pool of 4, unless it says otherwise.

- **Not checked for any package:** wasm64 and Python 3.15 in a real kernel,
  machines with other core counts, Firefox and WebKit.
- **Not audited:** every other package with a threads build. The audit covered
  the packages with such a line only.
- **An explicit HiGHS `threads` option above 1** still creates threads that
  stay.
- **torch after `torch.jit.fork` leaves one thread** of the pool (3 of 4
  taken in a kernel, 7 of 8 with 4 cores): a second library with threads of
  its own does not get its threads then (by design: the pools have torch's
  own sizes).
- **`torch.jit.fork` in TorchScript warns** "your model computation is
  overflowing, safe_narrow_cast<>() failed" (wasm32, threads flavor; open,
  cause not looked at; the results are right).

## Tests do not see what a kernel sees

- **The package test runtime has the pool of a kernel**, 4 threads and 2 cores,
  since pytester build 5; packages built before were tested with 16 threads
  and up to 8 cores. Older thread tests still park threads or set a number
  of threads for that; not needed any more. Only numexpr and rapidfuzz state
  the threads they keep with the fixture `thread_pool` so far (open).
- **A `noarch` Python package is tested once**, against the no-threads build
  of what it depends on (open). Not jax: it is in one recipe with jaxlib, and
  the CI job of each flavor tests it with the jaxlib it just built.
- **Recipe tests do not run in a JupyterLite kernel.** "All tests passed" for
  a threads build says nothing about its threading unless the test uses it.
- **pyjs's own suite preloads all shared libraries**, so an `import` there is
  not a real library load; only the tests written for it are.

## Terminal (cockle)

- **Commands built with threads cannot print in a real cockle terminal** until
  cockle is fixed (shared-memory buffer passed to `TextDecoder`); only our
  tester has the fix.
- **Not ported:** findutils (wasm32), grep, sed, tree, less, nano, vim, jq,
  git2cpp.

## Build, CI and tooling

- **GitHub macOS runners get cancelled;** osx-arm64 packages are built on a
  developer Mac. `generic-testing` for osx-arm64 is still missing.
- **CI jobs end after 6 hours** and a runner's disk is full after about
  five pytorch builds. Pull request checks and the publish job on main run one job per
  wasm platform. clang and jax were built locally.
- **The channel index lags behind uploads** (seen: 25 to 40 minutes). A build
  or site started in between takes the old package.
- **A local rebuild under the same file name** hits a stale package cache;
  raise the build number.
- **Test runner flake on linux:** `bin/playwright` belongs to two packages and
  could point at a deleted environment ("chromium is not installed"). Fixed in
  pytester build 1 for `pytester`; scipy-tests, numpy and openblas call
  `playwright install` themselves and still have it.
- **A pull request with a merge conflict runs no checks**, without a message.
- **`emforge port`:** 12 recipes name a source commit the old repo lacks.
- **Version bump bot:** runs daily (`bump-recipes.yaml`; GitHub starts
  scheduled runs hours late or not at all). A pull request check builds only
  the changed recipe and what it lists in `extra: test-with`, not everything
  that depends on it. An R package that uses the native conda-forge
  package at build time must stay at that version.
- **`emforge prune-channel` was never run for real;** old builds pile up on
  the channel.
- **`emforge status` on a Mac** does not see the linux-64 compilers.

## Browsers and demos

- **Everything with threads was tested in Chromium only.** Firefox and WebKit:
  not checked. pyjs's CI job for threads has never run on GitHub.
- **jax demo** (derthorsten.github.io/jax-threads-demo): live, on the
  relinked kernel.
- **xeus-cpp demo:** on a branch, not live yet.
- **A check that runs all cells does not see a thread that dies:** the demo
  check scripts now fail on a `RuntimeError` or abort in the console.
