# Changes made while porting

Recipes are copied from the old repo (`emscripten-forge/recipes`, branch
`emscripten-6x`) with `emforge port add`. This file lists every place where
the ported recipe deliberately differs from the old one, and why. Add an entry
in the same commit as the change. Version bumps and build-number resets are
not listed.

## Decided together

- **ABI pin** (all compiled packages): only the compiler packages export
  `emscripten-abi`. The old repo exported it from the compiler (`==6.0.8`),
  from cross-python and from emscripten-core (`>=6,<7`), so packages carried
  two different pins.
- **ABI flavor**: the build string of `emscripten-abi` is the flavor
  (`nothreads`, `pthreads`); compilers export `nothreads_*`. New packages
  `emscripten-mt_emscripten-wasm32/64` are the threaded flavor. See AGENTS.md.
- **python**: based on old-repo pull request 8716 (stdlib extension modules as
  side modules). Different from that pull request: `python` is the stdlib
  itself, there is no `python-core` and no meta package; `python-ssl`,
  `python-sqlite3`, `python-lzma`, `python-cjkcodecs`, `python-test-modules`
  are opt-in and a recipe that needs one lists it.

- **Flag removal in emcc**: new `emscripten-core` patch `0008`; `emcc` drops
  the flags in `EM_FORGE_REMOVE_FLAGS`, which the compiler packages set per
  flavor. See AGENTS.md.

- **Default flavor**: the `pthreads` build of `emscripten-abi` is
  down-prioritized, so environments get no threads unless they ask
  (`emscripten-abi=*=pthreads_*`). Its build string now carries the build
  number (`pthreads_2`, was a fixed `_0`).

## Fixed because it was wrong or would break

- **emscripten-core**: patch `0005` (LLVM profile runtime) dropped, emscripten
  7.0.5 already ships `libclang_rt.profile` separately; patch `0001` rebased.
- **cross-python**: no `emscripten-abi` export (it compiles nothing). No
  `python =3.14` pin: the build python follows the `python` entry of
  `variant.yaml`, so one cross-python serves every Python version.
- **python-dev**: exports `python_abi` like `python` does. Run exports are not
  transitive, so a recipe with only `python-dev` in host got no pin.
- **python**: one recipe builds every Python version listed under `python` in
  `variant.yaml` (3.14 and 3.15); version, checksum and patches are chosen
  per entry. Nothing in the scripts names a version anymore (`build.sh`
  defaulted to 3.14, the test scripts had `python3.14` paths).
- **python**: libmpdec and expat come from the packages `mpdecimal-static`
  and `libexpat-static` instead of CPython's bundled copies (rule: prefer the
  system library; the bundled libmpdec is removed in 3.16).
  `libpython-static` depends on both; `lib/pythonX.Y/static/libmpdec.a` and
  `libexpat.a` are gone, embedders link `lib/libmpdec.a` and
  `lib/libexpat.a`. HACL* stays bundled (no standalone library).
- **python**: patches `0008`, `0009`, `0010` deleted. `0008` and `0010` were
  commented out; `0009` patched a script the build never runs.
- **python** (wasm64): configured with upstream's emscripten `config.site`
  (the wasm32 one). Before, wasm64 got an empty file, so none of upstream's
  "this does not work on emscripten" settings applied.
- **python** (3.15): new patch `3.15/0018` exports
  `_Py_emscripten_signal_clock` from libpython (`EMSCRIPTEN_KEEPALIVE`);
  `_testinternalcapi` reads it and failed to load as a side module.
- **python**: `libpython-static` and `python-dev` pin their sibling packages
  by version and build (`same_build` in `recipe.yaml`), not with
  `pin_subpackage`: with two Python versions in one recipe, rattler-build
  0.81 resolved `pin_subpackage('python')` there to the other version's build.
- **mpdecimal**: built with `-fPIC`, and with `emmake`. `libmpdec++` was
  always compiled with `-pthread` (hardcoded upstream); in the no-threads
  flavor the compiler now removes it.
- **python**: removed the `pyjs >=6` run constraint of pull request 8716; it
  protected pyjs builds that do not exist on this channel. Removed a stale
  comment about `-sUSE_PTHREADS=0`.
- **zlib**: removed the block that renamed `libz.so.1.3.2` to `libz.so` and
  patched the cmake files with sed. With emscripten 7 cmake installs the
  unversioned library by itself (`CMAKE_PLATFORM_NO_VERSIONED_SONAME` from the
  compiler package), and the block failed because there was nothing to rename.
  The backup file of the remaining sed is no longer packaged.
- **sqlite**: built from the amalgamation (pull request 8716). Dropped the
  unused `zlib-static` dependency. Thread safe in the threaded flavor
  (`SQLITE_THREADSAFE` was hardcoded to 0).
- **openssl3**: `no-threads` was hardcoded; it now follows the flavor.
- **liblzma**: removed the deprecated `-sUSE_PTHREADS=0` (it contradicts the
  `-pthread` of the threaded flavor); `--disable-threads` follows the flavor.
- **zstd**: multi-threading was hardcoded off; it follows the flavor, and the
  test compresses with worker threads in the threaded flavor.
- **generic-testing**: version 0.4.0 from pull request 8716, plus three checks:
  a package with compiled files depends on exactly one `emscripten-abi`; a
  package pinned to `pthreads` is really compiled with `-pthread` (and the
  reverse, without the `--allow-pthread` flag); a package that depends on
  `python` also depends on `python_abi`.
- **zlib, zstd, openssl3** (tests): the cmake call of the test passes
  `${CMAKE_ARGS}`. Without it cmake assumed 32 bit pointers on wasm64 and
  refused zlib's own cmake config.
- **Threaded flavor switched on** (`emscripten-mt` in `variant.yaml`): every
  compiled package is built twice. From the old-repo branch `threads`:
  `emscripten-core` patch `0007` (dlopen in a thread, rebased to 7.0.5),
  Python configured with `--enable-wasm-pthreads`, three thread tests. The
  old branch's own compiler variant (`wasm_threads`) is not used: here the
  flavor is the compiler package `emscripten-mt`.
- **publish workflow**: the upload step also runs after a failed build (one
  late failure threw away everything built before it); `emforge upload`
  skips `output/broken`.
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
- **pyjs_code_runner** (build 2): patch `0001`, the test server sends COOP /
  COEP headers; patch `0002`, it serves the `pyjs_runtime_browser.mjs` of the
  pyjs package when there is one, instead of making its own from the `.js`.
  Both should go upstream to `emscripten-forge/pyjs-code-runner`.
- **numpy** (2.5.5): built with its bundled BLAS / LAPACK in both flavors;
  openblas needs the flang compiler, which is not ported. Patch `0002`
  (flang calling convention for the LAPACK wrappers) is switched off until
  then: with the bundled LAPACK it made `np.linalg` trap ("unreachable").
  The old `threads` branch applied it to its threaded numpy all the same.
  The selector `"threads" not in c_compiler_version` is gone (the flavor is
  the compiler package here); `build.sh` uses openblas when the host env
  has it.
- **numpy** (build.sh): no `sed -i` (it differs between linux and macOS); the
  shebang hack for `cython` is removed, it was not needed.
- **numpy, pytest**: `python` in host next to `python-dev`, so the package is
  built per Python version.
- **emscripten-core** (build 4), patch `0009`: when a thread loads a library
  or looks up a function, the main thread catches up at once. Upstream does
  that part only in the main thread's event loop; a main thread that runs
  Python and waits for the thread never gets there (numpy's thread tests hung
  in the first test).
- **emscripten-core** (build 5), patch `0010`: a thread that is never joined
  gave its worker back only through a message read in the main thread's
  event loop, so the pool ran dry after as many such threads as the pool is
  large. The main thread now takes those workers back when the pool is empty.
- **pyjs** (build 5): built from the branch `threads2` of `DerThorsten/pyjs`
  at a fixed commit instead of the 7.0.0 tarball plus patches (the thread
  support is not released). The GIL is released while Python is idle, threads
  have their own asyncio loop (`asyncio.run` in a thread works), `time.sleep`
  in a thread is the real sleep. The pool is `PTHREAD_POOL_SIZE_STRICT=2`:
  more threads at the same time than the pool has workers is an error
  ("can't start new thread"), not a hang.
- **numpy**: patch `0005` runs numpy's own thread tests in the threaded
  flavor (they were all skipped on wasm) and skips the three that need a
  subprocess.
- **nlohmann_json, xtl, pybind11_json**: header-only, so one build for both
  ABI flavors (no threaded variant, no `emscripten-abi` pin). `nlohmann_json`
  no longer asks for `clang`. `pybind11_json` no longer builds per Python
  version; its `patches/0001-no-bitsize-check.patch` is deleted (it was not
  applied, and the file was a saved web page, not a patch).
- **xtl**: the test in the xeus-cpp kernel is off until xeus-cpp is ported.
- **pyjs** (build 6): no JSPI in the threaded runtime (`pyjs.can_run_sync()`
  is False). Python calls go through emscripten's JS trampoline there, so a
  Python stack cannot be suspended; trying it aborted the page.
- **xeus-python** (0.19.2, build 4): built from the commit of pull request
  jupyter-xeus/xeus-python#721 (pyjs >= 7), not from a release. `python` in
  host and build, so there is one build per Python version. The static
  libraries it links are the ones of this channel's Python (system expat and
  mpdec, no sqlite / openssl / lzma). Its tests are the `test/wasm` files of
  the source, plus `xeus_test_threads.py` (Python threads in the kernel).
- **xeus-python** (threaded flavor): a pool of 4 thread workers, or as many
  as the page that loads the kernel asks for with the module option
  `pthreadPoolSize`. `build.sh` rewrites one line of `xpython.js` so the
  thread workers start from the kernel's own source: a kernel is loaded by a
  loader and does not know its URL, and this way no loader has to know about
  threads.
- **xeus-tester** (build 3): the test server sends COOP / COEP headers; a
  kernel built with threads is only run in a worker in the browser (not in
  node, which has no web workers, and not on the page's main thread); a test
  file that does not finish in `XEUS_TESTER_TIMEOUT` seconds (300) fails
  with the page's console output instead of waiting forever.
- **ipython** (9.19.1): pure Python, so no compiler and no ABI flavor. Run
  dependencies as in its `pyproject.toml` (`jedi` and
  `ipython_pygments_lexers` were missing, `backcall`, `pickleshare`,
  `pexpect` and `typing_extensions` are not needed). The patch for asyncio
  used `traceback` without importing it.
- **emscripten-core** (build 6): the C libraries that emsdk ships prebuilt
  (`libc*.a`) are deleted from the package. They are built before our
  patches are applied, so they never had the changes of `0002`, `0009` and
  `0010` to the C sources (a threaded program that is not `-fPIC` failed to
  link: `undefined symbol: _emscripten_thread_is_gone`). emcc builds the
  ones a build needs from the patched sources, as it always did for the
  `-fPIC` ones.
- **pyjs** (build 6): a pool of 4 thread workers instead of "cores + 4", or
  as many as whoever creates the runtime asks for:
  `initialize({moduleOptions: {pthreadPoolSize: 16}})`.
- **pyjs_code_runner** (build 3), patch `0003`: asks for 16 thread workers
  (numpy's thread tests start 16 threads at the same time).
- **emscripten-core** (build 7), patch `0009` again: the main thread also
  answers a thread's library sync right away. It did the work at once since
  build 4 but answered from a promise callback, which a main thread that
  waits (in `join`, for the GIL) never runs: the first import of an
  extension module inside a thread hung. **pyjs** (build 7) and
  **xeus-python** (build 5) are rebuilt with it, and both test it (a thread
  is the first to use `python-cjkcodecs`).
- **xeus-python** (build 6), patch `0001`: with threads, the kernel gives up
  the GIL when it goes back to the event loop (`pyjs_release_gil`). It kept
  it, so a thread whose work ended after the cell's code was waiting
  (`await asyncio.to_thread(...)` with a sleep, a file read or an import in
  it) never ran again. Tested as a cell (`threads_cell`). Should go into the
  xeus-python pull request, and `pyjs_release_gil` into `pyjs.h`.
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
- **flang_emscripten-wasm** (ported): built with 2 jobs on Linux and up to 6
  on macOS instead of 1 (it took hours).
- **libflang-rt**, **openblas** (ported): also built in the threaded flavor
  (the old comment that flang cannot build for shared memory did not hold:
  both pass their tests). Threaded openblas is built with `USE_LOCKING=1`:
  it stays single-threaded inside, but several Python threads may call it.
- **scipy** (ported): also built in the threaded flavor (needs
  emscripten-core build 9, see above). The test suite leaves out
  `test_10_finite_time` (shgo): it expects a finer clock than the browser
  gives.
- **libflang-rt**: the test changed its JS with `sed -i`, which fails on
  macOS; it uses python now.
- **scipy**: the full test suite (`scipy-tests`) runs in one mode only, in a
  worker without preloading (how a kernel runs), not in all three: three
  runs of up to 15 minutes for each of 4 variants took CI 2 h 50 min per
  platform. The short test of `scipy` still runs in all three modes.
- **scipy**: `pybind11` comes from the build environment (header-only; the
  conda-forge package cannot be installed for emscripten). `scipy-tests`
  no longer needs `gmpy2` (not ported).

## Known, not fixed yet

- numpy has no openblas (see above): `np.linalg` and `@` are slower than in
  the old channel.

- Threaded pyjs: a page that loads it must be cross-origin isolated (COOP /
  COEP headers). At most 4 Python threads (or `pthreadPoolSize`) can be alive
  at the same time while the main thread does not return to the browser's
  event loop.
- Threads: the dynamic linker still relies on every thread adding its table
  entries in the same order (emscripten's design). Patch `0011` removes the
  two ways we saw that break; others are not known.
- Threaded pyjs: a thread cannot call JavaScript (no `pyjs.js` in threads).
- Threaded xeus-python: only tested with the kernel in a worker. There, with
  pyjs build 6: `await asyncio.to_thread(...)`, a thread that calls
  `loop.call_soon_threadsafe` of the main loop, and a thread that starts a
  thread while the main thread waits in `join` all work (tried by hand in
  the lite demo, not a recipe test).
- numpy's full test suite (`numpy-tests`, with pyjs build 6 and
  `pyjs_code_runner` build 3, in a browser worker with and without preloaded
  libraries and on the main thread): no failures in either flavor. No
  threads: 47807 passed, 2122 skipped (Python 3.15: 2136). Threads: 47877
  passed, 2085 skipped (3.15: 2099). 36 xfailed and 6 xpassed everywhere.
  What the skipped tests are has not been looked at.

- Threaded Python uses the JS call trampoline, not the wasm-gc one (as in
  the old `threads` branch): JSPI stack switching does not work there.
- `cross-python` has version 3.14.3 but serves every Python version.
- Python >= 3.15 warns on every start ("Could not find the platform standard
  library directory") when `lib/python3.X/lib-dynload` does not exist. In an
  env without extension packages it does not (conda ships no empty folders).
  The recipe's test creates it; embedders (pyjs, xeus-python) must do the
  same, or the `python` package must ship a file there.
- Nothing is built for `emscripten-wasm64` yet.
