# general

## Known issues

- **Older notes not rechecked:** slicot test, boost cmake config, `-fopenmp`
  not stripped, `zstd-static` without a version file, `lua-static` paths,
  variant pins of `fftw-static` and `libgeogram`, r-base findings.

## Upstream

- [ ] **jupyterlite/xeus**: on a cross-origin isolated page the kernel can read
  a half written answer of a drive request and dies ("Fatal Python error:
  PyGILState_Release"). Reported: draft pull request jupyterlite/xeus#396.
  Until then our sites build from `DerThorsten/jupyterlite-xeus-loader`,
  branch `pr393-coincident-test`.
- [ ] **jupyterlite** (`@jupyterlite/services`): `DriveFS` should turn any
  failure of a drive request into `EIO`, not let a JavaScript exception
  through the file system call. Draft: branch `drivefs-errors-as-errno` in the
  jupyterlite fork (not type-checked).

## Changes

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
- **Threaded flavor switched on** (`emscripten-mt` in `variant.yaml`): every
  compiled package is built twice. From the old-repo branch `threads`:
  `emscripten-core` patch `0007` (dlopen in a thread, rebased to 7.0.5),
  Python configured with `--enable-wasm-pthreads`, three thread tests. The
  old branch's own compiler variant (`wasm_threads`) is not used: here the
  flavor is the compiler package `emscripten-mt`.
- **publish workflow**: the upload step also runs after a failed build (one
  late failure threw away everything built before it); `emforge upload`
  skips `output/broken`.
- **Every ported Python package**: `python` in build and in host (next to
  `python-dev`). With `python-dev` alone nothing pins the Python version:
  one package, for one Python, without `py3xx` in the build string. With
  `python` in host only, the build stops with "Version mismatch: host=3.14,
  build=3.15". A hard-coded `cross-python_emscripten-wasm32` is
  `cross-python_${{ target_platform }}`. Scripts use `${PYTHON}` and
  `${PIP_ARGS}`, not `${{ PYTHON }}` (that is a recipe variable). Not
  repeated per recipe below.
- **bioconda** is now the last channel (`emforge.toml`): the Bioconductor
  recipes have their Bioconductor dependencies in `build:` too (R loads them
  on the build machine), and only bioconda has those natively. Nothing from
  bioconda ends up in our packages.
- Headers the libc++ of emscripten 7 no longer brings in through other
  headers (as boost-cpp above), fixed with a compiler flag `-include <header>`:
  **shap** (`<algorithm>`, `std::fill` in `kernel_explainer_utils.h`),
  **dynare-preprocessor-pylib** (`<iterator>`, `std::move_iterator` in
  `EquationTags.hh`; `<algorithm>`, `std::ranges::equal` in
  `macro/Expressions.cc`), **torchvision** (`<ctime>`; the header that lacks it is
  `torch/csrc/stable/macros.h` of our libtorch package). All three should go
  upstream. **segyio**: `-DBUILD_TESTING=OFF`; its bundled catch2 has the same
  problem (`std::nothrow` without `<new>`) and the C++ tests were never run.
- Why these got through: the recipe tests run in pytester, whose runtime has
  a pthread pool of 16; a kernel has 4. `test_numexpr_threads.py` and
  `test_scipy_threads.py` first start threads that only wait until 4 are
  free (as `test_jax.py` does), then run.

## Known, not fixed yet (older notes)

Some are outdated (threads can call JavaScript now, wasm64 is built). The
current list is `KNOWN_ISSUES.md` and the notes of each recipe.

- Version updates of the old repo, taken with `emforge port update`
  (2026-12-25): cohomcalg 0.33, flex 2.7.13, highspy 1.16.1, hypothesis
  6.170.26, mathilda 0.7026, numcodecs 0.18.0, peewee 4.5.4, photutils
  3.2.0, r-clue 0.3-69, r-gdtools 0.6.1, r-jsonlite 2.1.0, utfcpp 4.1.0,
  xtensor-blas 0.24.0, zarr 3.5.0. Ours on top:
  - **highspy**: build number back to 0 (the merge kept our 1).
  - **mathilda**: `BUILD_PLATFORM=Linux` for make and `set -e`: 0.7026
    takes the platform from `uname`, and on a Mac it compiled the wasm
    build against Homebrew and Apple's Accelerate
    (`'Accelerate/Accelerate.h' file not found`).
  Not taken yet: duckdb 1.5.3, xgboost 3.0.3, onetbb 2023.3.0, openexr
  3.4.19 (merge cleanly; long builds), coreutils 9.13 and rapidfuzz 4.0.0
  (conflicts in `recipe.yaml`).
- The cockle fix above is only in our tester. Real cockle terminals bundle
  unpatched cockle: commands built with threads cannot print there until
  jupyterlite/cockle is fixed (`src/commands/runner/wasm_command_runner.ts`,
  `write()`: `slice` instead of `subarray` when the buffer is shared). Not
  reported upstream yet.
- Cockle commands not ported yet: findutils (built and passed on wasm64,
  wasm32 was cut off), grep, sed, tree, less, nano, vim, jq, git2cpp.
- xeus-cpp (see **clang** build 7, **cppinterop** build 2 and **xeus-cpp**
  build 2 above): the kernel's headers (`xcpp.data`) are copied from the
  emscripten sysroot (`emscripten-core`) and clang's resource folder
  (`clangdev-static`) at build time: rebuild xeus-cpp when either changes.
  The test of **xtl** in the kernel can be switched on once xeus-cpp is on
  the channel.
- xeus-cpp, both flavors: a lambda written directly as the argument of a
  function template, in a top-level statement of a cell
  (`timed("x", [] { return 1.5; });`), can stop the kernel ("memory access out
  of bounds"). The compiler in the kernel crashes while it mangles a name
  (`clang::MangleContext::mangleName`); whether it does depends on the body
  of the template. With the lambda in a variable first
  (`auto f = [] { ... }; timed("x", f);`) it works. Not fixed: it needs a
  clang with debug information to find.
- A recipe that sets plain `RUSTFLAGS` loses the thread flags of rust-nightly
  (cargo then ignores the per-target ones); set
  `CARGO_TARGET_<TARGET>_RUSTFLAGS` instead, as ripgrep does.
- Users of anyio (pycrdt) need `python-ssl` in run: its asyncio backend
  imports `ssl`.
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
- With threads, a ctypes callback (a libffi closure) only works in the thread
  that made it: it is a slot in that thread's function table (emscripten
  patch 0011). Called in another thread, in either direction, it ends the
  kernel (seen in the browser, 2026-12-20). No test in a recipe, since it
  cannot pass.
- With threads, a JavaScript object (`pyjs`) belongs to the Python thread
  that made it: each thread is a web worker with objects of its own. Used in
  another thread it raises `RuntimeError`. `js.globalThis` works in every
  thread and is that thread's worker scope (no `window`, no `document`).
- A Python thread can only wait for a JavaScript promise (`pyjs.run_sync`,
  `await` in `asyncio.run`) where the browser has JSPI; without it both
  raise `RuntimeError`. `run_sync` of a Python
  awaitable inside a thread's running event loop raises (await it there).
- JupyterLite with the threaded xeus-python, "Run All Cells" only: the
  output of a cell that started a thread is sometimes not shown (stdout
  lines, once a whole cell). The kernel sends every message with the right
  parent (logged on the page, 2026-12-20); the page loses it. With "Run All"
  the kernel sends `execute_input` of the next cell before `execute_reply`
  of the one before. Run cell by cell, everything is shown. Cause not found.
- `cross-python` has version 3.14.3 but serves every Python version.
- Python >= 3.15 warns on every start ("Could not find the platform standard
  library directory") when `lib/python3.X/lib-dynload` does not exist. In an
  env without extension packages it does not (conda ships no empty folders).
  The recipe's test creates it; embedders (pyjs, xeus-python) must do the
  same, or the `python` package must ship a file there.
- Nothing is built for `emscripten-wasm64` yet.
- Every link with `-pthread` prints "warning: $PThread: redundant __deps
  entry: $cleanupThread", "$invokeEntryPoint: redundant __deps entry:
  $getWasmTableEntry" and "emcc: warning: warnings in JS library compilation
  [-Wjs-compiler]". The entries come from the `emscripten-core` patches
  `0010` and `0014`. With `-Werror` on the link line (configure checks) the
  link fails in the threads flavor only; sympow works around it. Fix: drop
  the two redundant `__deps` entries from the patches and rebuild
  `emscripten-core`.
- r-reticulate: R calling Python calling R ... about 50 levels deep overflows
  the stack of the JavaScript engine (node) and ends R. Tested in node only,
  not in a browser or in xeus-r. Its recipe test runs with one Python version
  (the `libpython` the solver picks), not with each.
- `libpython` with threads: a thread that already made a ctypes callback
  before Python's first C call in it (or before the library was loaded) may
  have taken the table slot of the call trampoline; Python then stops with
  "the table slot of the call trampoline is taken in this thread".
