# Known issues and limits

State of 2026-12-24, channel `emscripten-forge/7x-experimental` (emscripten
7.0.5). What was changed and why is in `PORTING_CHANGES.md`; what should go
upstream is in `UPSTREAM.md`. This file only lists what does not work, works
only within limits, or was never checked.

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

Checked on 2026-12-24 in a real JupyterLite kernel, wasm32, pool of 4.

| Package | State in the threads flavor |
|---|---|
| rustworkx | build 1: rayon's pool has one thread per reported core (or `RAYON_NUM_THREADS`), started at import and kept (`import rustworkx` takes 2 of the 4 threads of a kernel); fewer when fewer are free. Open: imported while no thread is free, the importing thread is the only worker, and a parallel function called from another thread later waits forever (as build 0 always did). Not run in a real kernel |
| numexpr | build 2: one thread per reported core, started at import and kept (`import numexpr`, or `import pandas` with numexpr installed, takes 2 of the 4 threads of a kernel); no `exit` when a thread cannot start |
| primecount, primecountpy | primecount build 1: a thread per reported core with the caller as one (1 in a kernel), started by the first larger count and kept; it takes what it gets. Not run in a real kernel |
| scipy | build 3: `scipy.fft` keeps (reported cores - 1) threads from its first transform on (1 in a kernel) and takes what it gets; HiGHS keeps a worker per two reported cores less the caller (none in a kernel, 1 with 4 cores; per Python thread that solves); `mmread` / `mmwrite` take a thread per reported core during a call, or what is free, or none. HiGHS option `threads` above what is free: no abort any more, but no solve (status 4), and the scheduler holds every free thread for the rest of the session (scipy has no reset) |
| pytorch, libtorch | build 5: both pools sized by the reported cores; in a kernel 1 thread kept after the first parallel operation, 2 more after the first `jit.fork`, none by `torch.compile`; one Python thread fits next to it |
| numba | build 2: the default number of threads is the reported core count, kept from the first parallel call; parallel mode works with scipy installed. Open: parallel code called from two Python threads at the same time. numba's threading layer here (workqueue) is not made for that, upstream too: it prints "Concurrent access has been detected" and aborts the runtime (seen with 8 threads; with 4 it went on with wrong results). Not run in a real kernel yet |
| umap-learn | 0.6.1: runs on the threads of numba (above); its progress bar (tqdm, also when it is not shown) keeps one more: 3 of the 4 threads of a kernel are taken after a fit. Not run in a real kernel |
| highspy | 1.16.1 build 1: HiGHS's own default, a worker per two reported cores with the caller as one (no thread in a kernel; 1 kept with 4 cores, per Python thread that solves, given back when that thread ends or by `Highs.resetGlobalScheduler(True)`). Option `threads` above what is free: no abort any more, but no solve either (model status `kNotset`), and the scheduler holds every free thread until `resetGlobalScheduler` |
| cdshealpix | build 3: serial on every wasm target (wasm64 had thread pool errors): takes no thread, `num_threads` is accepted and not used |
| x264 | per encoder, by default 3 frame threads for 2 reported cores and one for the lookahead: all 4 of a kernel, until the encoder is closed. With fewer free `x264_encoder_open` returns NULL; `i_threads = 1` takes none. Not run in a real kernel |
| mocpy | build 2: serial on every wasm target (wasm64 had thread pool errors) |
| jax, jaxlib | build 3 works; one code path in XLA (`SchedClosure`) still starts a thread directly and would abort with no free worker (not reached by any test) |
| numcodecs | build 1: Blosc keeps one thread per reported core (at most 8) from its first larger call on the main thread (2 of the 4 threads of a kernel), until `numcodecs.blosc.set_nthreads(1)`; in other Python threads it takes none. It takes what it gets. The other codecs have no threads. Not run in a real kernel |
| libvpx | no threads unless the caller asks (`g_threads`, `threads`); an error, no abort, when one cannot start. Not run in a real kernel |
| numpy | no threads of its own; correct from Python threads |
| xgboost | 3.5.0: keeps (reported cores - 1) threads from its first parallel call on (1 in a kernel), whatever `nthread` says; takes what it gets, also none. Reading a text file or external memory takes more threads during the call. Not run in a real kernel |
| openblas, scikit-learn, lightgbm, python-duckdb, pyarrow, opencv | serial: threading is compiled out. They work but never use a thread. pyarrow still reports 8 CPU threads (`pa.cpu_count()`, `pa.io_thread_count()`): Arrow built without threads takes that as its number of tasks at a time (upstream's fixed 8), no thread is behind it, and `set_cpu_count` only changes the number. In an environment that also has pandas and numexpr the same pyarrow work left 2 of 4 threads taken (presumably pyarrow imports pandas there, and pandas numexpr) |
| onetbb-static | not checked: nothing uses it |
| joblib | no threads in either flavor: on emscripten joblib reports 1 CPU and runs every job in the calling thread, also with `prefer="threads"`; `n_jobs` of scikit-learn changes nothing (open: its thread backend could work in the threads flavor) |

- **Not checked for any package:** wasm64 and Python 3.15 in a real kernel,
  machines with other core counts, Firefox and WebKit.
- **Not audited:** every other package with a threads build. The audit covered
  the packages above only.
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

## xeus-cpp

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

## Packages

- **onnxruntime** is on the channel in all four variants. What a user must know:
  - The threads flavor is onnxruntime's threads build: the env must be
    created with `CreateEnvWithGlobalThreadPools`; with a plain `CreateEnv`,
    `CreateSession` fails ("the env must be created with ...").
  - A program that uses the WebGPU provider must be linked with `-sJSPI=1`
    or `-sASYNCIFY=1`. Only JSPI is tested (headless Chromium, software GPU;
    the test model runs 582 of its nodes on WebGPU, 318 stay on the CPU
    provider). Not tested: ASYNCIFY, a real GPU, WebGPU in a worker.
  - The runtime does not exit when `main` returns after a WebGPU session
    (the device keeps it alive).
- **passagemath on Python 3.15:** on the channel (28 recipes).
  passagemath-qepcad and passagemath-symbolics exist for 3.14 only (not
  looked at). The version is 10.8.16; 10.8.17 is not taken yet.
- **pytensor-base: not for Python 3.15** (upstream asks for `<3.15`).
- **numpy has no openblas:** `np.linalg` and `@` are slower than in the old
  channel.
- **A variadic call through ctypes can pass a wrong `int`** (gone with
  libffi 3.8.3: cffi has it since its build 1, ctypes gets it when `python`
  is built again): a 32-bit variadic argument that is the last one
  and directly follows a 64-bit one arrives as garbage. `printf("%.1f %d")`
  on both platforms; on wasm64 also `"%s %d"` and `"%ld %d"` (pointers and
  `long` are 64-bit there). Fine: `"%d %s"`, `"%s %s"`, `"%s %ld"`,
  `"%d %d %d"`, `"%s %d %d"`. Both flavors. Calls that are not variadic are
  fine. cffi's recipe tests it.
- **opencv** (build 7 with our gdcm and openjpeg):
  `imencode` / `imdecode` of JPEG 2000 and DICOM fail (no temporary files on
  emscripten; files work); the DICOM reader fails for images that are not
  square; OpenJPEG refuses very small images.
- **arpack:** its C interface cannot be called (hidden string lengths of our
  flang); call the Fortran routines.
- **flang:** a COMMON block declared with different sizes in different files
  is not safe (weak instead of common symbols). `flang-weak-common` and the
  `FFLAGS` lines in lapack, slicot and arpack are no longer needed and still
  there.
- **xleaflet:** built against xwidgets 1.0 with a patched version check;
  nothing runs it.
- **Python 3.15 warns at every start** when `lib/python3.15/lib-dynload` does
  not exist; embedders must create it.
- **`cross-python` has version 3.14.3** but serves every Python version.
- **Rust:** a recipe that sets plain `RUSTFLAGS` loses the thread flags; use
  `CARGO_TARGET_<TARGET>_RUSTFLAGS`.
- **Users of anyio** (pycrdt) need `python-ssl` in run.
- **Older notes not rechecked:** slicot test, boost cmake config, `-fopenmp`
  not stripped, `zstd-static` without a version file, `lua-static` paths,
  variant pins of `fftw-static` and `libgeogram`, r-base findings.
- **reticulate with a shared libpython:** branches exist, not reviewed.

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
- **A pull request that changes only `prefixed/` builds nothing.**
- **A pull request with a merge conflict runs no checks**, without a message.
- **`emforge port`:** the self-restarting port runs are switched off (jobs
  rebuilt the same recipes); `port try` stops at an unknown name; 12 recipes
  name a source commit the old repo lacks.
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
