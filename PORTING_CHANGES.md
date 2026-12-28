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
  1.4: that sed is gone, patch `0001-cmake-config-with-one-library` instead.
  The cmake config of 1.4 wants both libraries when `find_package(ZLIB
  CONFIG)` names no component; we ship them in two packages, so either one is
  enough now. The source comes from the GitHub release (same file, same
  checksum): one of four CI jobs got something else from zlib.net.
- **sqlite**: built from the amalgamation (pull request 8716). Dropped the
  unused `zlib-static` dependency. Thread safe in the threaded flavor
  (`SQLITE_THREADSAFE` was hardcoded to 0).
- **openssl3**: `no-threads` was hardcoded; it now follows the flavor.
- **liblzma**: removed the deprecated `-sUSE_PTHREADS=0` (it contradicts the
  `-pthread` of the threaded flavor); `--disable-threads` follows the flavor.
- **zstd**: multi-threading was hardcoded off; it follows the flavor, and the
  test compresses with worker threads in the threaded flavor.
  Build 1: `zstdConfig.cmake` can be read twice (as in the old repo).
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
- **emscripten-core** (build 10): ships a config file
  (`opt/emsdk/upstream/emscripten/.emscripten`) that names its own clang and
  binaryen. Without one emcc takes the first `clang` on PATH, and another
  package can replace `bin/clang` (clang of conda-forge, needed by its R on
  macOS): R packages were then compiled with clang 23 instead of 24.
- **Every ported Python package**: `python` in build and in host (next to
  `python-dev`). With `python-dev` alone nothing pins the Python version:
  one package, for one Python, without `py3xx` in the build string. With
  `python` in host only, the build stops with "Version mismatch: host=3.14,
  build=3.15". A hard-coded `cross-python_emscripten-wasm32` is
  `cross-python_${{ target_platform }}`. Scripts use `${PYTHON}` and
  `${PIP_ARGS}`, not `${{ PYTHON }}` (that is a recipe variable). Not
  repeated per recipe below.
- **r-base** (both versions): no Python-linked R (`r-py` output, patch 0015,
  `python-dev`). The native helper R builds on macOS (system clang and conda
  gfortran, no Quartz, library paths fixed with `install_name_tool`). No PDF
  manuals even if TeX is installed. `Rscript.wasm` is left out of the prefix
  replacement: with threads the prefix string has no closing zero byte in
  the file, and replacing it broke the file. Threaded R has a pool of 4
  workers (`PTHREAD_POOL_SIZE`): without it R hangs as soon as a package
  starts a thread pool.
- **r-base** 4.6.2 build 3, 4.5.3 build 8: linked again with emscripten-core
  build 16, nothing else changed (the build number is raised by hand: there
  are no migrations yet). The main module is `lib/R/bin/exec/R`, the R that
  runs the tests of the R packages in node; `Rscript` is not a main module.
  A test checks, in the threads flavor, that it no longer has
  `PThread.finishedThreads.add` and has `PThread.numLogicalCores`. No other
  package needs a rebuild: R packages pin the version of r-base (`x.x`), not
  its build, and xeus-r and r-main link their own main module.
- **r-base** (both versions): builds on Linux again. The R that runs during
  the build is compiled with gfortran there too, as on macOS. The recipe
  asked for gcc and the Linux runtime of flang with `if: linux`, which is
  about the target (wasm): a Linux machine got gfortran, `build.sh` still
  called flang (ours, for wasm, without a Linux runtime), and configure
  stopped with "linking to Fortran libraries from C fails". Not seen before
  because the r-base packages on the channel were built on a Mac. The
  selector is gone, so the build string does not depend on the machine.
- **xeus-r**: no Python (patch, `r-main-module-abi`, variant prefix removed);
  the same worker pool as R in the threaded flavor. Not built for R 4.6:
  conda-forge has no `r-irdisplay` for it.
- **r-base64enc**: no kernel test (it needed xeus-r, which needs
  r-base64enc).
- **r-rcppthread** (new, 2.4.0) and **r-rvinecopulib**: the threaded flavor
  keeps its threads (the "disable multi-threading" patch is applied in the
  normal flavor only).
- **r-ellipsis**: stays noarch (`noarch_allowed` in `emforge.toml`).
- **freetype**: no `-matomics -mbulk-memory` in the normal flavor.
  **pcre2**: `sed -i.bak` (macOS).
- **pandas**: C compiler added (it was C++ only); no `pytz`, no `tomli`.
- **pandas** (build 1, only a test added): `test_pandas_numexpr_scipy.py`
  runs pandas with numexpr installed and `scipy.fft` in one runtime. It
  says that `import pandas` starts the threads of numexpr (one per core),
  that numexpr's threads did the arithmetic of a large frame (the size of
  the last calculation they got), and that `scipy.fft` takes one thread
  less than cores of what is left: 3 of 4 threads with 2 cores (one Python
  thread still fits), 7 of 8 with 4 cores, and with 4 threads and 4 cores
  numexpr has all 4, `scipy.fft` computes on the calling thread and a
  Python thread start raises `RuntimeError`.
- **scikit-learn**: no shebang hack on `cython`. OpenMP is still off.
- **scikit-learn** (build 1, only the test changed): the test says that
  scikit-learn is serial in both flavors and takes no thread of the pool:
  first import and fits in a Python thread; k-means, histogram gradient
  boosting and a random forest with `n_jobs` None, 2, -1 and 64. joblib
  reports 1 CPU on emscripten and runs every job in the calling thread
  (`prefer="threads"` too), so `n_jobs` changes nothing.
- **umap-learn** 0.6.1: needs **numba** build 4 (same pull request);
  `num_threads.patch` is gone, umap runs on the threads of numba in the
  threads flavor (old repo: one thread always). Run requirements as
  upstream; a test (there was none).
- **statsmodels**: tests fit an OLS and an ARIMA model (was: import only).
- **pywavelets**: 1.4.1 to 1.10.0 (meson; the old one does not build with
  numpy 2); patch for `setup.py` dropped.
- **shapely**: no `pip` in host.
- **openjpeg**, **lcms2**, **libwebp**: thread support follows the flavor
  (was hard-coded off); built through `emcmake cmake ${CMAKE_ARGS}` /
  `--host=$HOST`; only the library is built, so the tiff, png, jpeg and
  zlib dependencies of their command-line tools are gone.
- **libwebp** (build 1): only a new test (encode and decode with the flags of
  `pkg-config`, with threads also in libwebp's worker threads). The `sed`
  lines of the old repo for the `.pc` files are not taken: the prefix in
  them is replaced when the package is installed, and `include/webp` in
  `libsharpyuv.pc` is upstream's (`#include "sharpyuv/sharpyuv.h"`).
- **harfbuzz**: patch "disable threads" dropped; C compiler added.
  **libraqm**: generic-testing added.
- **pillow**: `jpeg-static` and `zlib-static` do not exist, they are
  `libjpeg-turbo-static` and `libzlib-static`; lcms2 is on; `pybind11` in
  build; tests check every codec and round-trip an image.
- **kiwisolver**: build dependencies named (pip fetched them from PyPI);
  a test that solves constraints.
- **contourpy**, **matplotlib**, **scikit-image**: `pybind11` from the build
  environment, as scipy. matplotlib links the system freetype, qhull,
  harfbuzz, libraqm and sheenbidi. scikit-image: run dependencies as
  upstream requires them (`tifffile` in; `matplotlib-base`, `pywavelets`,
  `pooch` out); no `sed -i` and no hand-set link flags in `build.sh`.
- **fonttools**: 4.39.4 to 4.69.1, with its Cython extensions. Ours because
  the conda-forge one needs conda-forge's compiled `brotli`.
- **pyyaml**: C compiler added (it had none: no `emscripten-abi` pin).
  Build 1 has the C extension (`yaml.CSafeLoader`, `yaml.CSafeDumper`,
  libyaml): build 0 was pure Python, because without `cython` in the build
  environment pyyaml leaves its extension out without an error.
  `PYYAML_FORCE_LIBYAML=1` makes that an error now; the test asserts
  `yaml.__with_libyaml__` (was: import only).
- **tornado**: `python-ssl` at run time.
- **simplejson**: build 1 no longer depends on `numpy`. The recipe had
  `numpy` in host (and `cython`, `extension-helpers` in build), none of
  which simplejson uses; numpy's run export made every install of
  simplejson pull numpy. `python` at run time; the C compiler instead of
  the C++ one; `REQUIRE_SPEEDUPS=1`, so a C extension that cannot be built
  is an error (it was built before, too).
- **propcache**, **ruamel.yaml.clib**: `python` at run time.
- **yarl**: `pip` in build.
- **msgpack-python**: build 1 has the C extension (`msgpack._cmsgpack`).
  Build 0 set `MSGPACK_PUREPYTHON=1` and was the pure Python fallback in
  every variant, although built per flavor with the compiler. The recipe
  runs cython itself (the git archive has no generated `.c` file); the test
  asserts the extension is the one in use (was: import only).
- **sqlalchemy**: build 1 has the Cython extensions
  (`sqlalchemy.cyextension`). Build 0 was pure Python in every variant,
  although built per flavor with the compiler: without `cython` in the
  build environment sqlalchemy leaves them out without an error.
  `REQUIRE_SQLALCHEMY_CEXT=1` makes that an error now; the test asserts
  `sqlalchemy.util.has_compiled_ext()` and uses sqlite databases in memory
  (`python-sqlite3` in the test environment; was: import only).
  2.1.10: the extensions are modules such as `sqlalchemy.engine._row_cy`,
  with a Python file of the same name as fallback, so the test looks at the
  file that was loaded, not at the module name.
- **xeus-r** (threads): the thread workers start from the kernel's own
  source, as in xeus-python. Emscripten starts them from "its own URL",
  which for a kernel is the URL of whatever loaded it.
- **rust-nightly**, **maturin**, **rpds-py**: Rust packages need
  `${{ compiler("c") }}` (emcc links them; it also gives the ABI pin). No
  `rustup` in build scripts. The threaded flavor builds Rust's standard
  library from source with `+atomics,+bulk-memory`: the prebuilt one has
  none, and the link fails ("--shared-memory is disallowed").
- **rust-nightly** (build 2): built once, not once per Python
  (`python >=3.12` in build). Its activation now sets the thread flags
  itself when the threaded compiler is active (std built from source,
  `+atomics,+bulk-memory`, for the emscripten targets only); its scripts are
  named `*_zz-rust-nightly.sh` so they run after the compiler's. A recipe
  that sets plain `RUSTFLAGS` loses these flags (cargo ignores the
  per-target ones then).
- **jiter**, **pydantic-core**, **orjson**, **cramjam**, **cryptography**:
  as rpds-py; `setuptools-rust` and `MATURIN_PYTHON_SYSCONFIGDATA_DIR`
  removed; `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` because pyo3 does not
  know Python 3.15 yet. **orjson**: no dependencies (`cffi`,
  `typing_extensions` removed); in the threaded flavor its
  `.cargo/config.toml` is removed, because it points cargo at the vendored
  crates only and std's own dependencies are not among them. A patch makes
  its build script ask for the target architecture: for wasm64 on Linux it
  switched on its avx512 code (x86_64 build machine, 64-bit Python) and
  did not compile; the wasm64 packages on the channel were built on a Mac.
  The build number stays: the packages do not change.
- **gmp**: no `sed -i` (differs between Linux and macOS).
  **gmpy2**: `setuptools` in build.
- **hdf5**: thread safety follows the flavor (`ALLOW_UNSUPPORTED`, as
  conda-forge); the system zlib instead of emscripten's port
  (`-sUSE_ZLIB=1` removed); SZIP off on purpose; program link flags and the
  unused `settings/` folder removed.
- **h5py**: no downloads from PyPI during the build; C compiler, not C++.
- **lightgbm**: `-pthread` is no longer stripped from its CMakeLists (the
  normal compiler removes it itself, the threaded one should keep it).
  OpenMP is still off.
  Build 1 (tests only): `test_lightgbm.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a fit in a Python thread, and that a
  fit takes no thread and gives the same result with `n_jobs` unset, 1
  and 64.
- **lightgbm**, **iminuit** (scikit-build-core): `cmake --version` runs once
  before pip. scikit-build-core gives cmake 5 seconds to answer and then
  says "Could not find CMake"; the first start of a new cmake can take
  longer. **iminuit**: `pybind11_DIR` from the build environment.
- **lxml**: nothing but the Python pin; it needs our `libiconv`.
- **yarl**: `python` in run; no downloads from PyPI during the build.
- **numcodecs**: `python-lzma` in run (`numcodecs.lzma` needs the stdlib
  `lzma`, an opt-in package).
- **numcodecs** (build 1): Blosc (the vendored c-blosc) in the threads
  flavor has a pool of its own, a thread per reported core by numcodecs'
  default, used on the main thread and kept. When a thread did not start
  (`blosc.set_nthreads` above what the runtime has free, or the default
  next to another library's threads) the call failed with `RuntimeError:
  error during blosc compression: -1`, and the threads that had started
  were never given back: nothing could start a thread afterwards. Patch
  `0002-blosc-takes-the-threads-it-gets.patch`: the threads are created
  before the barriers that count them, c-blosc goes on with the ones that
  started and remembers that number (`blosc.get_nthreads()` says it); with
  fewer than two the calling thread does the work. The same in the flavor
  without threads, where a number above 1 was an error. The test file now
  has thread tests (`thread_pool`, also with 8 threads and 4 cores).
  Measured: 2 threads kept with 4 / 2, 4 with 8 / 4, none after
  `set_nthreads(1)`; none in a Python thread that is not the main one.
- **rapidfuzz**: `CMAKE_ARGS` was set but not exported, so the toolchain
  flags never reached scikit-build-core; on macOS it then passed `-arch`.
  **rapidfuzz**, **soxr-python**: the `cmake --version` warm-up.
  **rapidfuzz** 3.14.7 -> 4.0.0 (old repo, `emforge port update`): the
  build requirements are those of its `pyproject.toml`
  (`scikit-build-core >=0.11`, `hatch-fancy-pypi-readme`,
  `cython >=3.1.6,<3.4.0`; the old repo dropped cython, we had no bounds).
  4.0.0 has a thread pool of its own in place of taskflow; it takes the
  threads it gets and never more workers than cores. The test now checks
  that the compiled extension is used (the build can fall back to pure
  Python) and runs `process.cdist` with more workers than free threads.
- **r-wasm-tester** (build 2): runs R built with threads. A thread's worker
  is started from the tester's file; there it now loads only R's JavaScript
  and how to find R's libraries.
- **r-rvinecopulib**: a test that fits with one core and with four.
  1.0.0.1.0 (version update, 2026-12-28): the "disable multi-threading" patch
  (a rewritten thread pool, to do without RcppThread) is replaced by a small
  one: both flavors use RcppThread, and without threads its pool has no
  workers. Second patch: `vine(cores = 2)` fits the margins in forked
  processes since 1.0, which emscripten does not have; they are fitted one
  after the other, as on Windows.
- **r-multicool** 1.0.2 (build 1), **r-ks** 1.15.4 (build 1): built for R 4.6
  too (both had `skip: r_base >= 4.6.0`; r-ks therefore had 4 packages
  instead of 8). r-multicool: the patch that removes `-pthread` from
  `src/Makevars` is gone: the compiler of the flavor without threads drops
  the flag, the other one needs it (`allPerm(nThreads = )` starts threads).
  Its test checks results now, also with several threads against one; C++
  compiler listed.
- **libtiff**: cmake was called without `${CMAKE_ARGS}` (on wasm64 its config
  files then claimed 4-byte pointers), and `LDFLAGS` was overwritten.
- **xeus-r** (build 3), with threads. Found in the browser; the recipe test
  runs in node, which starts workers on the fly and cannot see either:
  - the kernel ended its emscripten runtime at the first message of a thread
    worker, and with it all thread workers; every later thread failed with
    "Resource temporarily unavailable". It now keeps its runtime.
  - a pool of 8 workers instead of 4: RcppThread packages use two threads
    per core.
- **python** (build 12), with threads: the wasm-gc call trampoline is now
  used there too (it was the JS trampoline, which breaks JSPI). Two causes:
  its module did not link against a shared memory (`build.sh` links it with
  `--shared-memory`), and only the main thread had it in its function table
  (patch 0019: every worker puts it at the same index and takes that index
  out of its free table slots, or a ctypes callback goes over it). The tests
  require the wasm-gc trampoline in both flavors now.
- **pyjs** (build 11, `threads2` at 10c197b): no longer switches JSPI off
  with threads. **xeus-python** (build 10): a test cell that needs
  `pyjs.run_sync`, in both flavors, wherever the runtime has JSPI.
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

- **graphviz**: `python` in host of the shared build step (it compiles the
  Python binding; `python-dev` alone pins no version, so both
  `graphviz-python` builds would have been made with one Python). Cost:
  `graphviz-static` and `graphviz` are built once per Python too, although
  they do not use it.
- **httpx2-jsfetch, huggingface_hub, tabicl**: no longer `noarch: python`
  (they need emscripten-only packages, so they are not for every platform);
  built once per Python with `cross-python`, as `ipython` is. No compiler,
  so no ABI flavor.
- **pytorch**: `python` in host of the shared build step (as for graphviz;
  `libtorch` is therefore built once per Python too).
- **numba**: its own parallel mode (`parallel=True`, `prange`, the parallel
  ufunc target) works in the threaded flavor, with the `workqueue` threading
  layer and at most 4 threads by default. The old repo switched it off
  everywhere; that is now only the case without threads. What it needed
  (patch 0011): numba's code generator declares some C functions of the
  threading layer with other types than they have (`void` instead of a
  result, pointer-sized integers instead of `int`), which wasm refuses to
  link; the functions compiled code calls are exported from the workqueue
  module; the check "no parallel on 32 bit" is lifted for emscripten.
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
- **clang**: every output lists the compiler in its own build requirements.
  An output of a recipe with a shared build step solves its own host
  environment; without the compiler nothing there says which ABI flavor to
  take, so the threaded `clangdev-static` was pinned (exact) to the
  `llvm-static` without threads and could not be installed. Rule for such
  recipes: an output with flavored packages in host needs the compiler.
- **httpx2-jsfetch**: `python-ssl` in run (httpx2 imports `ssl`, which is
  not in the default python).
- **llvm**: the test of `llvm-static` refused to be compiled with
  `-pthread` (`#error`), which the pthreads flavor always does. LLVM itself
  stays without threads (`LLVM_ENABLE_THREADS=OFF`) in both flavors; the
  test still asserts that.
- **llvmlite** (with threads): a module that llvmlite links and loads at run
  time (what numba's JIT does) is linked with `--shared-memory` and with
  emscripten's start-up code for thread-local storage (`crtbegin-mt.o`, which
  the build copies into `llvmlite/binding`). Without them a threaded Python
  refuses the module ("mismatch in shared state of memory", then
  "tlsInitFunc is not a function"). Nothing changes without threads.
- **llvmlite** (build 2): a module that llvmlite links at run time is also
  linked with compiler-rt (`libclang_rt.builtins.a`, the PIC archive emcc
  made for libllvmlite.so, copied into `llvmlite/binding`; emcc does the
  same for every side module, and the linker takes only what is used). Numba code on wasm64 does i128 arithmetic (overflow
  checks on 64-bit integers), which becomes calls to `__multi3` and similar,
  and the main module (pyjs) does not export them: "Dynamic linking error:
  cannot resolve symbol __multi3" (seen in tabicl's numba test on wasm64).
  New test `test_wasm_execution_engine_links_compiler_builtins`.
- **llvmlite, numba**: `python` in host next to `python-dev`; `${PYTHON}`
  in the scripts; numba installs with `${PIP_ARGS} --no-build-isolation`.
- **kissfft**: the test's cmake call passes `${CMAKE_ARGS}` (on wasm64 it
  could not read the package's cmake config, which says 8-byte pointers).
- **lazy-object-proxy, msgspec, fast-histogram, pyclipper, pyroaring,
  marisa-trie**: as the rule above (`python` in build and host, `--no-build-isolation`,
  build tools such as `setuptools` in build); `${{ PYTHON }}` / `$PYTHON` in
  the scripts is `${PYTHON}`; fast-histogram calls pip with `${PIP_ARGS}`
  instead of `--no-deps -vvv`.
- **audioop-lts, unicodedata2, ndindex, texture2ddecoder, tinyarray,
  logbook, memory-allocator**: as the rule for every ported Python package.
  **unicodedata2**, **logbook**: the pip call is in `recipe.yaml`, `build.sh`
  deleted (it ran pip without `${PIP_ARGS}`); `python` in run.
  **tinyarray**: no `LD_LIBRARY_PATH` in front of pip. **memory-allocator**:
  `${PIP_ARGS}` instead of `--no-deps -vvv`; `ninja` in build.
  **logbook**: `python-ssl` in run (`import logbook` imports
  `logbook.handlers`, which imports `ssl`).
- **logbook** (build 1), patch `0001`: the Cython speedups read the size of
  their cache (a dict) with `PyList_GET_SIZE`; on wasm64 that aborted the
  first log call (`Assertion failed: PyList_Check(op)`). Should go upstream.
- **unicodedata2, logbook, memory-allocator, texture2ddecoder** (tests): do
  more than import (unicodedata2: names, lookup, normalization and its
  Unicode version; logbook: the Cython `_speedups` extension and a log record
  in a `TestHandler`; memory-allocator: the checks of the doctests in its
  compiled module `memory_allocator.test` as pytest tests; texture2ddecoder:
  BC1 blocks decoded to known BGRA pixels).
- **gsl** (`gsl-static`): a test that compiles and runs a program (Bessel
  function, normal distribution, integration, BLAS dot product) in node;
  `set -e` in `build.sh`.
- **csdp** (`csdp`, `libcsdp-static`): the headers are in `include/csdp/` (were
  in `include/` itself, with names like `index.h`). The programs export `FS`,
  so that a problem can be put into their file system. The library is made
  with `emar` (patch `0002`). New tests: upstream's two tests (`theta1`,
  `g50`, both with the optimum 23) and its example for the library. CSDP's
  only threads are OpenMP, for which we have no runtime: one thread in both
  flavors.
- **xsimd, cli11**: header-only, so one build for both ABI flavors (no
  threaded variant, no `emscripten-abi` pin), as nlohmann_json. **xsimd**:
  no longer builds its test suite into the package (`bin/test_xsimd.js`,
  `.wasm`, an HTML page and a playwright script were shipped in `bin/`);
  the `-DEMSCRIPTEN` workaround for those tests is gone. Both have a test
  that compiles a small program against the headers and runs it in node.
  **cli11**: no C compiler. Both install with `ninja -C build install`
  (`cmake --install` fails: the compiler package's `cmake` wrapper adds
  `-DCMAKE_TOOLCHAIN_FILE`, which `--install` refuses).
- **r-sourcetools**: C++ compiler added (the package is C++).
- **r-bitops, r-sys, r-snowballc, r-truncnorm, r-fastmatch, r-bit** (tests):
  check results (`stopifnot`) instead of only printing them or checking that
  functions exist.
- **uuid-utils, pycrdt, tokenizers, clarabel**: as rpds-py:
  `${{ compiler("c") }}` in build (emcc links the Rust objects; gives the ABI
  pin and the two flavors), `python` in build and host, `pip` in build,
  `${PIP_ARGS}`, `MATURIN_PYTHON_SYSCONFIGDATA_DIR` and `-vvv` removed,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` (Python 3.15).
- **pycrdt**: `cffi` and `setuptools-rust` removed (not used: a maturin /
  pyo3 package); `python` in run; `python-ssl` in run: pycrdt needs anyio,
  whose asyncio backend imports `ssl`, and `_ssl` is a package of its own
  here (`Doc()` failed with "No module named '_ssl'"). Build number 1 (local
  rebuild after the failed test; never uploaded as 0).
- **tokenizers**: `PYO3_CROSS_LIB_DIR=${PREFIX}/etc/conda` removed (the
  activation of rust-nightly sets it).
- **clarabel**: `crossenv`, `cargo-bundle-licenses`, `setuptools-rust` and
  the run dependency `cffi` removed (not used); `scipy` / `openblas` no
  longer repeated in the test requirements (scipy is a run dependency, and
  BLAS / LAPACK come from scipy at run time); a second test solves an SDP,
  the part that needs LAPACK.
- **ripgrep**: the link flags are added to
  `CARGO_TARGET_WASM{32,64}_UNKNOWN_EMSCRIPTEN_RUSTFLAGS` instead of
  `RUSTFLAGS`: with `RUSTFLAGS` set cargo ignores the per-target flags, and
  the threaded flavor would be built without atomics. Tests: `run_modularized`
  and `cockle-tester` are not ported; `test_rg_node.cjs` runs `rg.js` in node
  (version, PCRE2, matches, exit codes, a directory with ignore and hidden
  files). `test_rg.mjs` (cockle) is kept but unused until cockle-tester is
  ported. Build number 2 (local rebuilds). Build 4 (3 was local): built for
  wasm64 again (it was skipped there until rust-nightly build 5); the test also checks
  `--max-filesize`, which needs the file sizes from `stat()`.
- **rust-nightly** (build 5; 3 and 4 were local builds): on wasm64 the libc crate vendored in the Rust
  source did not match emscripten 7.0.5's C headers. `struct stat` had
  `st_size` at offset 24 instead of 32 (`nlink_t` is `unsigned long`,
  `blksize_t` is `int`), so `std::fs::metadata().len()` was 0 for every
  file (ripgrep's default mmap search found nothing). A comparison of 70
  structs and 41 types (C and Rust programs that print sizes, alignments
  and field offsets) found more on wasm64: `clock_t` and `suseconds_t` are
  `int` (`struct tms`, `timeval.tv_usec`), `msghdr` and `cmsghdr` lack the
  padding of 64-bit musl, `statvfs` has a padding field that only 32-bit
  has, `sem_t` is 32 bytes, and `pthread_mutex_t`, `pthread_rwlock_t` and
  `cpu_set_t` are 8-byte aligned. wasm32 matched already and is unchanged.
  New patch `0001-libc-emscripten-wasm64-types-and-structs-as-in-the-C-headers.patch`;
  It patches the copy in `library/vendor` (shipped in rust-src); `build.sh`
  copies the file to `vendor/` (x.py builds the prebuilt std from there)
  and updates both `.cargo-checksum.json` files. `-Zbuild-std` (threaded
  flavor) does not use rust-src's vendor folder: it downloads std's
  dependencies from crates.io. So `build.sh` adds
  `libc = { path = 'vendor/libc-0.2.191' }` to std's `[patch.crates-io]`
  in the installed `library/Cargo.toml`. The test runs that comparison
  (`tests/libc_abi.py`) for wasm32 and wasm64 and reads a file's size
  through `std::fs::metadata` (`tests/stat_size.rs`), with the prebuilt std
  for wasm32 and wasm64 and with `-Zbuild-std` for wasm64. Crates that call
  libc themselves still get it from crates.io, unpatched: on wasm64 their
  `stat` etc. stay wrong until libc is fixed upstream. Rust packages whose
  wasm64 builds were made with build 2 are rebuilt with a raised build
  number (wasm64 only; their wasm32 packages were fine).
- **cysignals** (1.13.1): a signal inside `sig_on()` ended the runtime with
  an uncaught `WebAssembly.Exception`: the old patch 0003 skips the
  trampoline setup, but the handlers still jumped to it. That includes
  `sig_error()`, which the error callbacks of PARI and NTL use. New patch
  `0004-emscripten-jump-to-sig_on-without-the-trampoline.patch` jumps to
  `sig_on()` directly (to be sent upstream). The test was `import cysignals`
  only; it now runs `sig_on`/`sig_off`, `sig_retry`, `sig_check` and
  `sig_error`. `python` added to host, `ninja` to build, `PIP_ARGS` used.
  Limits that stay on this platform: there is no asynchronous signal (Ctrl-C
  does not interrupt a `sig_on()` block), and `abort()` or a WebAssembly
  trap (null pointer, stack overflow) is not caught: it ends the runtime.
- **cpp-argparse** (folder `argparse`): header-only, so one build for both
  ABI flavors (no threaded variant, no `emscripten-abi` pin). Built through
  `emcmake cmake ${CMAKE_ARGS}` and ninja (it called plain `cmake`).
- **cppinterop-tblgen** (native): `install -Dm755` does not exist on macOS;
  `mkdir -p` and `cp`.
- **cppinterop**: `generic-testing --allow-pthread` added (as clang). Built
  in both flavors.
- **xeus-cpp**: a real test. `xeus_test_xcpp.cpp` runs as five cells in the
  kernel, in node and in a browser (`xeus-tester --shim split-cells`): the
  standard library, a function and a value kept between cells, an exception
  thrown and caught in a cell, the pointer size of the platform. The old
  recipe only checked that files exist. `generic-testing` added. Not built
  with threads (`skip`), see "Known, not fixed yet".
- **mlir-python-bindings, torch-mlir, iree, ml_dtypes, iree-turbine,
  iree-host-tools** (ported, the IREE WebGPU stack for pytorch): as the rule
  for every ported Python package (`python` in build and host); every output
  of a recipe with a shared build step lists the compiler in its own build
  requirements (as clang). Cost: `mlir-static` and `mlir`, like graphviz,
  are built once per Python too. The `pytester =${{ pytester }}` pins are
  gone (no such keys in `variant.yaml`).
- **mlir-python-bindings**: new patch `0018`: with threads, a module the
  `WasmExecutionEngine` links at run time is compiled with
  `+atomics,+bulk-memory` and linked with `--shared-memory` and emscripten's
  `crtbegin-mt.o` (shipped in `mlir/_mlir_libs`), as llvmlite does; a
  threaded Python refuses a module without shared memory.
- **iree** (build 1), patch `wasm-linker-with-threads`: with threads, the
  compiler links code for the CPU (`llvm-cpu`, wasm) with `--shared-memory`
  and emscripten's `crtbegin-mt.o` (shipped in `iree/compiler`), as llvmlite
  does. Without it the threaded runtime could not load such code ("no
  executable loader registered for the given executable format
  'system-wasm-wasm_32'"). WebGPU did not need it.
- **iree** (build 2), patch `webgpu-imports-shared-memory`: the WebGPU
  driver's JavaScript reads strings (shader source) with `TextDecoder`, which
  does not take a view of a SharedArrayBuffer; with threads it copies first.
  Without it no WebGPU device could be made with threads
  ("device.createComputePipeline() returned null for builtin shader").
- **iree-host-tools**: built once, not once per Python (`python >=3.12` in
  build); no `skip: win`.
- **iree-turbine**: no longer `noarch: python` (it needs emscripten-only
  packages); built once per Python with `cross-python`. No
  `iree-boo-driver` command (a console script cannot run here). The test that
  uses `torch.compile` is skipped on Python 3.15 (see pytorch).
- **ml_dtypes**: `python-dev` in host instead of `libpython-static`;
  `${PIP_ARGS}`; the `cmake --version` warm-up.

- **rapidjson, eigen, doctest, cpp-expected, cpp-tabulate, eventpp, simde,
  tsl_ordered_map, fxdiv**: header-only, so one build for both ABI flavors (no
  threaded variant, no `emscripten-abi` pin), as xsimd. **eigen, simde,
  fxdiv**: no longer `noarch: generic` (they are in a wasm folder and their
  tests need the emscripten compiler). **rapidjson, doctest, cpp-expected,
  cpp-tabulate, eventpp, tsl_ordered_map**: a test that compiles a small
  program against the headers and runs it in node (was: file checks only or
  generic-testing only). **cpp-expected**: `build.sh` used `make` and built
  the package's test suite, which downloads catch2 and does not compile
  (`std::nothrow`); now `-DEXPECTED_BUILD_TESTS=OFF` with ninja.
  **fxdiv**: C compiler in build (was only `cmake`, so no compiler package),
  `emcmake` and ninja, `${CMAKE_ARGS}` in the test's cmake call. **simde,
  stb**: `${CMAKE_ARGS}` in the test's cmake call (wasm64).
- **howardhinnant_date-static**: a test that compiles and runs a program
  against the headers (calendar arithmetic, formatting, weekday).
- **wheel**: `python` in build and host, `pip` and `flit-core` in build, the
  pip call in `recipe.yaml` (`build.sh` deleted: it set `-sWASM_BIGINT` in
  `LDFLAGS`, which a pure Python package does not need, and ran pip without
  `${PIP_ARGS}`); no C compiler (pure Python); a test that writes and reads a
  wheel file.
- **joblib, traits, future**: as the rule for every ported Python package.
  **future**: no C++ compiler (pure Python); `setuptools` in build, `python` in
  run. **traits**, **joblib**: `setuptools` in build.
- **r-rappdirs, r-colorspace, r-xfun, r-class, r-nnet, r-sp, r-zoo** (tests):
  check results (`stopifnot`) instead of only printing them. **r-sp**: build
  number 2 (1 failed its own test locally; point in polygon is tested too).
- **hypothesis** (not ported): its 6.170 releases build with maturin (Rust
  extension); left for the Rust batch.
- **gdcm**: two staging builds instead of one. `gdcm-cpp` (C++ only, no
  python or swig, `GDCM_WRAP_PYTHON=OFF`) gives `gdcm-static`; `gdcm-python`
  (the same sources with the python module) gives `python-gdcm`. With one
  staging that had python in host, `gdcm-static` was built once per Python
  (py314/py315 in its build string) with the same content, which
  `emforge verify` refuses. `python` added to host (the port fix).
- **cpuinfo, lie, gap, singular, polymake, ...** (ported with `port try`):
  `python` in build becomes `python >=3.12` (port fix): Python is only a
  build tool there; without a version it is a variant and the package
  would be built once per Python.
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
- **polymake** (new, 2026-12-28; the line above named it before it was
  ported): the web page's files come from a fixed commit, not from the newest
  one. polymake itself starts no threads (`--without-openmp`), in both
  flavors. Patches 0005 and 0015 include `<exception>` and `<vector>`, which
  other headers of our libc++ do not bring in.
- **soplex, scip, pyscipopt** (build 1): soplex was built without Boost, so
  without its rational solver ("rational solve without Boost not defined!",
  found by polymake's configure): it looks for Boost's cmake files, and
  `libboost-headers` ships none. Both builds get a stand-in
  (`boost-cmake/`, as arrow). scip is built with `EXACTSOLVE=ON` (it
  switched itself off). Tests for both added.

- **llvmlite** (build 3): the linker inputs of `WasmExecutionEngine` are
  shipped as `clang_rt.builtins.wasmlib` and `crtbegin-mt.wasmobj` (were
  `libclang_rt.builtins.a`, `crtbegin-mt.o`). The notebook.link build
  dropped the `.a`, so numba failed at its first compile (`wasm-ld: cannot
  open .../libclang_rt.builtins.a`). wasm-ld reads them by content.

- **boost-cpp** (build 2): patch `safe_numerics/checked_result_operations.hpp`
  to include `<exception>`. It calls `std::terminate`, which the libc++ of
  emscripten 7 no longer brings in through other headers, so every user of
  the header (and the recipe's own test) failed to compile. Upstream has the
  same fix on `develop`; drop the patch with the boost release that has it.
  The tests also get `cmake` in their requirements (and the generator
  `scripts/gen_boost_deps.py` writes it): they used whatever cmake was on the
  machine.

- **gap** (build 2): the threads flavor is built with `-pthread`. `build.sh`
  unset `EMCC_CFLAGS` (which holds `-pthread` of `emscripten-mt`) and removed
  GAP's own pthread flags, so the threads package had no threaded code
  (generic-testing: "pinned to pthreads_* but no library was compiled with
  -pthread"). Both now only happen in the no-threads flavor.

- **gap** (build 3): GAP's garbage collector (GASMAN) scans the C stack for
  live objects, but wasm keeps locals off it. wasm32 no longer uses Asyncify
  for that: Binaryen's `--spill-pointers` pass writes the pointers to the
  stack, and `emscripten_scan_registers` (only there with Asyncify) is not
  called. wasm64 stays on Asyncify (the pass aborts there in Binaryen 7.0.5,
  "unhandled pointerType"). A program that links `libgap.a` on wasm32
  (passagemath-gap) must link with `-sBINARYEN_EXTRA_PASSES=--spill-pointers`
  too; before, its first collection aborted ("compile your program with async
  support"). New test in the build: `gc_test.g` holds objects only in C
  locals across forced collections and computes in groups (M12, M24, ...).
  GAP on wasm64 needs `-s 512m` (or less) at start, else it aborts (OOM).

- **cockle_fs** (build 4): a test of its own, `test_fs.js`: node loads
  `fs.js` as cockle does, checks the exported `FS`, `PATH`, `ERRNO_CODES`
  and `PROXYFS`, and writes and reads back a file. Before, only
  generic-testing ran.

- **bioconductor-biostrings**: version 2.80.2 -> 2.82.0. The old source URLs
  return 404 (Bioconductor `release/` moved on, no archive copy), so the old
  version cannot be fetched any more.

- **bioconda** is now the last channel (`emforge.toml`): the Bioconductor
  recipes have their Bioconductor dependencies in `build:` too (R loads them
  on the build machine), and only bioconda has those natively. Nothing from
  bioconda ends up in our packages.
- **bioconductor-rsamtools**: no `bioconductor-genomicranges` in `build:`.
  Ours is noarch, so the build environment took it too (first channel), and
  it asks for IRanges >= 2.47.3 while bioconda's native one is 2.46 ("no
  candidates were found"). It is not needed there: the build environment
  only gives the native libraries of the packages R loads, and
  GenomicRanges has none. The same will happen to every recipe that has a
  noarch package of ours with compiled dependencies in `build:`.

- **r-vctrs**: back from 0.7.4 to 0.7.3, the version conda-forge has natively.
  Cross-building an R package that uses vctrs loads the native vctrs on the
  build machine, and R aborts when its version differs from the wasm one
  ("DLL version (0.7.3) does not correspond to the package version
  (0.7.4)"); r-tibble, r-purrr and everything behind them failed. The recipe
  stays below 0.7.4 (`version-updates`) until conda-forge moves; the 0.7.4
  builds were deleted from the channel.
  2026-12-26: conda-forge has 0.7.4 now, so the same error came back the
  other way round ("DLL version (0.7.4) does not correspond to the package
  version (0.7.3)", seen in the build of r-dtwclust 6.0.1): 0.7.4 again, the
  limit is `<0.7.5`. Until it is on the channel, no R package that loads
  vctrs while it is built can be built.
- **r-openssl**: back from 3.0.0 to 2.6.0, the version conda-forge has
  natively, for the same reason as r-vctrs. r-gert did not build: lazy
  loading runs our R code of openssl on the native library, and 3.0.0 names
  functions that 2.6.0 does not have ("no such symbol R_kem_decapsulate in
  package .../openssl/libs/openssl.so"). The recipe stays below 3
  (`version-updates`) until conda-forge moves. The 3.0.0 builds on the
  channel have to be deleted, or the next build of r-gert takes them again.
  **r-gert**, **r-usethis**: unchanged, they build with it.
- **r-usethis** 3.2.2 (version update, 2026-12-28): imports `pak` now, which
  does not exist for wasm. A third patch removes it, as for curl and gh; only
  `create_from_github()` uses it, which needs gh.
- **r-dtwclust** 6.0.1 (version update, 2026-12-26): the native recipe
  (`recipes_native`) and the wasm recipe are updated together, they must have
  the same version (the bump bot had changed the native one only).
  `no_thread_usage.patch`, the same file in both, is made again for 6.0.1
  (`NAMESPACE` is written in another form there, and the sources include
  `R-gateways.h`); it does what it did.

- **cockle-tester** (build 1): the bundled cockle is patched in `build.sh`.
  cockle 1.10.1 decodes a command's output straight from its memory
  (`TextDecoder.decode` on a `subarray`); for a command built with threads
  that memory is a SharedArrayBuffer, which browsers refuse, so every line
  the command printed became a TypeError (coreutils with threads: 16 of 28
  checks failed). The patch copies the bytes when the memory is shared. Its
  own test takes cockle_fs from 7x-experimental (was 6x).

- **coreutils** (build 5), **awk**: ported unchanged; the threads variants
  pass with the patched tester.
  9.12 -> 9.13 from the old repo (`emforge port update`): the touch patch
  `0004` was refreshed there; build number back to 0 (the merge had our 5
  against the old repo's 0). Nothing depends on it.

- **jax** (`jaxlib`): bazel runs emcc with `EM_FROZEN_CACHE=0`. The emsdk
  Bazel toolchain sets `FROZEN_CACHE`, which forbids emcc to build a system
  library, and our `emscripten-core` ships none prebuilt (build 6): every
  side module failed to link ("FROZEN_CACHE is set, but cache file is
  missing: .../pic/libclang_rt.builtins.a"). The threads flavor passes
  `-pthread` as `--copt` / `--linkopt`: Bazel does not hand `EMCC_CFLAGS` to
  its actions, so that flavor would have been built without threads.

- **nlopt**: the output `libnlopt-static` is gone from this recipe. The
  recipe `libnlopt` builds the same package (same source, same cmake call);
  the old repo had both, and lint (`duplicate-package`) rejects that.
  Build 1: the Python package listed no compiler, so it had no ABI flavor:
  it was built once, without threads, and did not load in the threads Python
  ("mismatch in shared state of memory"). With `compiler('c')` and
  `compiler('cxx')` in `build` it has both flavors.
- **passagemath-ppl**: was in `recipes/` unchanged with no package on the
  channel: the port run that took it (31) built it before `ppl-static`
  existed ("No candidates were found for ppl-static") and kept it anyway.
  Now as the rule for every ported Python package
  (`cross-python_${{ target_platform }}`, `${PYTHON}`, `${PIP_ARGS}`,
  `setuptools` in build). The test computes the corners of a triangle (it
  only imported).

- **form** (build 1): rebuilt against gmp build 1. It is the one package on
  the channel that calls gmp's scanf functions (`gmp_sscanf` in
  `sources/float.c`), which trapped with gmp build 0. Searched: the sources
  of all 60 packages that need gmp. cadabra2, cypari, gmpy2 and python-igraph
  carry gmp's scanf code in their extension module but do not call it; they
  get the fixed gmp with their next build.

- **libffi-pthread, libffi-jspi, gthread-jspi**: `skip` for the variants that
  cannot exist (the old repo's `extra: ci: platforms` is not read here, and
  it had no flavors). All three are wasm32 only (libffi 3.5.1 has no wasm64
  port; gthread-jspi asserts a 32-bit layout). **libffi-pthread** is built
  with threads only: without `-pthread` its test stops with "stackSave is
  not defined", and that failure came first, so the threads variant was
  never built. **libffi-jspi** is built without threads only (with them its
  JSPI test fails: "trying to suspend JS frames").
  **reboundx, zengl**: wasm32 only, as in the old repo (wasm64: reboundx's
  first ctypes call stops in libffi's `ffi_call_js`, zengl's JavaScript
  uses 32-bit heap offsets; both "Cannot mix BigInt and other types").

- **qutip, spiceypy, dynare-preprocessor-pylib, peewee**: `python` in build
  (the rule for every ported Python package; they stopped with "Version
  mismatch: host=3.14, build=3.13"). **peewee** also `python` in host: it was
  built once, without `py3xx` in the build string; `setuptools` in build.
  **qutip**, **spiceypy**, **segyio**: `${PIP_ARGS} --no-build-isolation`
  (no downloads from PyPI during the build). **spiceypy**, **shap**: the
  `cmake --version` warm-up.
  **qutip** 5.4.0 (version update, 2026-12-26): upstream builds with
  meson-python now ("Cannot import build backend 'mesonpy'"): `meson-python`
  in build instead of `setuptools` and `packaging`, the cross file is
  passed (`-Csetup-args=--cross-file=${MESON_CROSS_PYTHON_FILE}`), and
  `scipy >=1.13` as upstream asks.
- **pymongo, asyncpg**: `python-ssl` in run (both import `ssl` on import).
  **scikit-bio**: `python-sqlite3` in run (`skbio.metadata` imports
  `sqlite3`). **torchvision**: `python-lzma` in run
  (`torchvision.datasets.utils` imports `lzma`).
- Headers the libc++ of emscripten 7 no longer brings in through other
  headers (as boost-cpp above), fixed with a compiler flag `-include <header>`:
  **shap** (`<algorithm>`, `std::fill` in `kernel_explainer_utils.h`),
  **dynare-preprocessor-pylib** (`<iterator>`, `std::move_iterator` in
  `EquationTags.hh`; `<algorithm>`, `std::ranges::equal` in
  `macro/Expressions.cc`), **torchvision** (`<ctime>`; the header that lacks it is
  `torch/csrc/stable/macros.h` of our libtorch package). All three should go
  upstream. **segyio**: `-DBUILD_TESTING=OFF`; its bundled catch2 has the same
  problem (`std::nothrow` without `<new>`) and the C++ tests were never run.
- **spiceypy** (wasm64; the old repo did not build it there): its CMake
  downloads the 32 bit CSPICE toolkit for emscripten, where `SpiceInt` and
  f2c's `integer` are `long`, so 64 bit on wasm64, while spiceypy passes
  `c_int`: the first ctypes call failed ("Cannot convert 10 to a BigInt").
  On wasm64 the recipe now brings the 64 bit toolkit (`int`) as a second
  source and hands it over with `CSPICE_SRC`. wasm32 is unchanged. `python`
  in run, generic-testing added.
- **xeus-pywrap**: links the static libraries of this channel's Python, as
  xeus-python does (system `libexpat.a` / `libmpdec.a`; no sqlite, openssl,
  lzma: "'$PREFIX/lib/libsqlite3.a', needed by 'xpywrap.js', missing");
  they are host requirements now. `python` in build and host, so there is
  one build per Python version (it was built for one only, and the test
  named `lib/python3.14`). **xeus-shakespearelang**: `build.sh` stops at the
  first error (`set -eux`); it only waited for xeus-pywrap.
- **xcanvas**: host requirement `xwidgets >=1.0,<2` (was `>=0.31.1,<0.32`).
  The xwidgets recipe was ported at 1.0.0 (0.31.1 plus the move to xeus 7),
  so nothing on the channel matched; xcanvas 0.8.0 builds against it
  unchanged.
- **rdkit**: compiled with `-include cmath`. `nanobind/operators.h`
  (nanobind 2.10 of conda-forge) calls `std::abs` without including
  `<cmath>`, which the libc++ of emscripten 7 no longer brings in through
  other headers ("no member named 'abs' in namespace 'std'" in
  `DataStructs/nbWrap`). The same cause as shap and torchvision above;
  should go upstream to nanobind. `libfreetype.a` is no longer in the list
  of cairo's libraries: rdkit's CMake adds it itself, and a side module is
  linked with `--whole-archive` ("duplicate symbol: af_blue_stringsets" in
  `libRDKitMolDraw2D.so`).

- **snappy**: the cmake call of the test (`build_tests.sh`) passes
  `${CMAKE_ARGS}`; without it the wasm64 test did not find Snappy, so
  `snappy-static` had no wasm64 package and arrow could not be built there.
- **iceberg-cpp**, **pytensor-base**: were in `recipes/` unchanged with no
  package on the channel, so the port run did not take their fixed versions
  from `prefixed/`; those are now the recipes (iceberg-cpp builds the vendored
  zstd library that `install` wants; pytensor-base lists `python` in build
  and run and skips Python 3.15, which pytensor 3.3 does not accept).

- **emscripten-core** build 15, **emscripten_emscripten-wasm64** build 4:
  the wasm64 compiler no longer passes `-DCMAKE_C_FLAGS=-m64` in
  `CMAKE_ARGS`. With it cmake ignored `CFLAGS` on wasm64 only, and a recipe
  that set `CMAKE_C_FLAGS` itself lost the `-m64` that tells the toolchain
  file the pointer size (cmr, jxrlib, libgit2). The toolchain file now also
  reads `EMCC_CFLAGS` (patch 0016). Recipes that pass
  `-DCMAKE_C_FLAGS="${CFLAGS}"` for this keep working.

- **leafmap**: `python-sqlite3` in run (the test failed with
  `No module named '_sqlite3'`).

- **opencv**: `-include atomic` (gapi's `gasync_context.hpp`:
  `no template named 'atomic' in namespace 'std'`).

- **astropy**: `python-lzma` in run of astropy-base (`No module named '_lzma'`).
- **opencv**: also `-include iterator` (`std::back_inserter` in gapi's `infer/ie.hpp`).

- **clangd**: only built in the threads flavor (`skip` for
  `c_compiler != "emscripten-mt"`). It is linked with `-sPROXY_TO_PTHREAD`;
  the compiler of the other flavor removes `-pthread`
  (`EM_FORGE_REMOVE_FLAGS`), so cmake's first link test failed ("em++:
  error: -sPROXY_TO_PTHREAD requires -pthread to work!", shown by cmake as
  "libstdc++ version must be at least 7.4") and nothing was ever built.

- **opencv**, the cv2 module (cmake links it; the `em++` relink at the end of
  `build.sh` never ran and is removed):
  - cv2 failed to load with `undefined symbol 'sqlite3_bind_blob'`: opencv
    links only `GDAL_LIBRARY` (`libgdal.a`), not what the static gdal needs.
    `GDAL_LIBRARY` now also names geos, proj, iconv and sqlite, and
    `WEBP_LIBRARY` names `libsharpyuv.a` (undefined next: `SharpYuvInit`).
    The `sed` lines that added these to the installed cmake files are gone.
    (`libsqlite-static` in host changed nothing: it was there already, as a
    dependency of `libgdal-core-static`.)
  - `duplicate symbol: cv::integrateColorTsdfVolumeUnit`: one object, taken
    twice. cmake names `libopencv_ptcloud.a` twice on the link line and
    wasm-ld takes `color_tsdf_functions.cpp.o` from both. Fixed with cmake
    policy CMP0156 (every static library once);
    `-Wl,--allow-multiple-definition` is removed again.
  - `pkg-config` in build: opencv finds ffmpeg with it only. The linux
    runners have one outside the build env; on a Mac opencv was built
    without ffmpeg.
  - `build.sh` now fails when cv2 leaves a symbol undefined that a static
    library of the host env defines (`wasm_imports.py` lists what a linked
    side module imports and does not export; `llvm-nm -u` shows nothing).
  - New test: no parallel framework, `cv2.getNumThreads() == 1`
    (`WITH_PTHREADS_PF=OFF`, also in the threads flavor).

- **opencv** (build 7) uses our gdcm and openjpeg. It found neither (`GDCM:
  NO`, `JPEG 2000: build`, its bundled openjpeg): `build.sh` set no
  `CMAKE_FIND_ROOT_PATH`, so `find_package` did not look in `$PREFIX`.
  - `-DCMAKE_FIND_ROOT_PATH=$PREFIX`. The configure summary then differs in
    `GDCM: YES (3.2.11)`, `JPEG 2000: OpenJPEG (ver 2.5.4)`, no bundled
    `libopenjp2`, and two things found as cmake targets now instead of as
    paths: libtiff and `Eigen3::Eigen`. Nothing else changed.
  - `OpenCVConfig.cmake` now looks for Eigen3, GDCM and OpenJPEG
    (`find_dependency`): the installed opencv targets name `Eigen3::Eigen`,
    `gdcmMSFF` and `openjp2`, and a program that links the static opencv
    needs them with their own dependencies. `lib/liblibopenjp2.a` is gone.
  - The C++ test passes `${CMAKE_ARGS}` (for the above), needs cmake 3.29
    (policy CMP0156) in place of `-Wl,--allow-multiple-definition` (without
    either: `duplicate symbol: cv::imread`, the same cause as for cv2), and
    memory may grow (the 32 MB were too small).
  - Tests, C++ and Python: the build information must say `GDCM: YES`,
    `JPEG 2000: OpenJPEG` and name `libgdal.a` (it only had to contain the
    words "GDAL" and "GDCM"); a DICOM file is read (gdcm), a JPEG 2000 file
    written and read (openjpeg), an ESRI ASCII grid read (only gdal can).
  - Seen while testing, not changed: `imencode` / `imdecode` of JPEG 2000
    and DICOM fail ("File system support is disabled"; opencv has no
    `cv::tempfile` on emscripten), files work. opencv's DICOM decoder mixes
    up width and height: only square images load.
- **gdcm** (build 1): zlib, expat, openjpeg and uuid are our packages
  (`GDCM_USE_SYSTEM_*=ON`; `pkg-config` in build, gdcm finds openjpeg with it
  only), not gdcm's bundled copies: `libgdcmzlib.a` defined the same symbols
  as `libz.a` (`deflate`, ...), which is a problem for whoever links both
  (opencv). `gdcm-static` no longer has `libgdcmzlib.a`, `libgdcmexpat.a`,
  `libgdcmopenjp2.a`, `libgdcmuuid.a` and depends on the four static
  packages. charls, the 8/12/16 bit libjpeg and socket++ stay bundled (no
  package of ours; their symbols clash with nothing in opencv's host env).

- **highspy** (build 1): its HiGHS is built with
  `-DHIGHS_NO_DEFAULT_THREADS=ON`, as the `highs` recipe is. In the threads
  flavor the first solve started a thread per two cores and kept them for
  good (`initialize_scheduler` with `available_core_count()`,
  `HighsTaskExecutor` never joins), so no Python thread could start in a
  kernel afterwards. One thread now unless the `threads` option asks for
  more. New test with 4 free threads (LP, MIP, then 4 Python threads).
- **highspy** (1.16.1 build 1): `-DHIGHS_NO_DEFAULT_THREADS=ON` removed, the
  cause fixed instead. Asking for more threads than the pool has left (option
  `threads`) ended the program: the constructor of `HighsTaskExecutor` threw
  with its started `std::thread`s unjoined (`std::terminate`). Patch `0003`:
  the threads are started first and wait; the scheduler gets the size of
  those that started. The default is HiGHS's own again, a worker per two
  cores the runtime reports with the caller as one of them: no thread in a
  kernel (2 cores), 1 with 4 cores. HiGHS still does not solve with another
  number of threads than the option says (model status `kNotset`), and its
  scheduler keeps what it took until `Highs.resetGlobalScheduler(True)`.
  Every Python thread that solves has a scheduler of its own, given back
  when the thread ends. One test file (`thread_pool`, also with 8 threads
  and 4 cores) replaces the two. The `highs` recipe (C++ library and
  program) still has the option.
- **mocpy** (build 3, tests only; the package is as in the next entry): the
  two test files are one, `test_import_mocpy.py`, with the `thread_pool`
  fixture of pytester in place of the hand-made parking of threads, run as
  `pytester --pool 4 8/4`. It asserts: first import and the cone
  computations in a Python thread take only that thread; no thread is kept
  after a call with `n_threads` None, 1, 2 or 64; every thread of the pool
  computes at the same time. Measured: mocpy takes 0 threads with 4 threads
  / 2 cores and 8 / 4.
- **cdshealpix**, **mocpy** (build 2 each; 1 was a local build): the
  bindings and the Rust crates `cdshealpix` and `moc` use rayon, except where
  `target_arch = "wasm32"`: there the same loops run on the calling thread.
  wasm32 was therefore fine in both flavors, wasm64 was not. cdshealpix
  built a new pool in every call (`num_threads=0`: one thread per core) and
  unwrapped the result: `pyo3_runtime.PanicException ... ThreadPoolBuildError
  ... Resource temporarily unavailable` when the pthread pool of the runtime
  had fewer threads (seen with 4 free threads and 10 cores, wasm64 threads;
  without threads no thread can start at all). mocpy asks for 8 threads by
  default (`num_threads` knows no emscripten), and `moc` also uses rayon's
  global pool. `build.sh` now replaces `target_arch = "wasm32"` by
  `target_family = "wasm"` in the binding and the vendored crates, so wasm64
  runs the code wasm32 always ran; `num_threads` / `n_threads` are accepted
  and ignored, as on wasm32. New tests with 4 free threads (the old ones only
  imported the package).
- **cdshealpix** (build 3, tests only): the two test files are one,
  `test_import_cdshealpix.py`, with the `thread_pool` fixture of pytester in
  place of the hand-made parking of threads, run as `pytester --pool 4 8/4`.
  It asserts: first import and a round trip in a Python thread take only
  that thread; no thread is kept after a call with `num_threads` None, 1, 2
  or 64; every thread of the pool computes at the same time. Measured:
  cdshealpix takes 0 threads with 4 threads / 2 cores and 8 / 4.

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
- **pyjs** 7.1.0: built from `threads2` with 7.1.0 merged in (commit
  8f144a6). From 6x: `patch` in build (the WebGPU port is patched at
  configure time; configure downloads it), the port's files under
  `share/pyjs/emdawnwebgpu` belong to libpyjs-static.
- **clang** (build 7), new patch `wasm-interpreter-threads` (only compiled
  in with threads, `__EMSCRIPTEN_SHARED_MEMORY__`; nothing changes without):
  clang's interpreter (`clang/lib/Interpreter/Wasm.cpp`) compiles the module
  of a cell with `+atomics,+bulk-memory` and links it with `--shared-memory`
  and emscripten's start-up code for thread-local storage
  (`/lib/wasm32-emscripten/pic/crtbegin-mt.o` or `wasm64-...` in the file
  system of the program, as in emscripten's sysroot; whoever links the
  interpreter in puts the file there). A threaded program refused the module
  before ("mismatch in shared state of memory"). And the constructors of the
  module (global initializers, top-level statements) are no longer run by
  `dlopen`: they are moved into one function, which the interpreter calls
  after `dlopen` has returned. `dlopen` runs constructors before the other
  threads know the module, so a thread started by a top-level statement
  (`std::thread t(f);`) ran in a worker whose function table did not have
  `f` ("invalid address in funcref table"). A C++ exception that leaves a
  top-level statement now arrives at the caller of the interpreter (xeus-cpp
  reports it), where `dlopen` swallowed it before ("Failed to load
  incremental module").
- **cppinterop** (build 2): rebuilt with `clang-interpreter-static` 7 (it
  contains the interpreter); nothing else changed. (There is no build 1 on
  the channel: that number was used up by local builds.)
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

- **pyjs** 7.1.0 build 1: `threads2` at 4ec48c7, with three fixes the new
  thread tests found (JSPI off reaches thread workers, WebGPU wait as first
  JavaScript use in a thread, asyncio's default executor stays in the pool).
  The patch for libexpat / libmpdec in `lib/` is gone: pyjs looks there itself.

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
- **pyjs** 7.1.0 build 2, **xeus-python** build 15: linked again with
  emscripten-core build 16 (needs that build on the channel). pyjs is at
  21b5d9a of its branch `threads-reused-worker` (threads2 plus tests for the
  compiler fixes). The smoke test of pyjs-dev now also checks, in the
  threads flavor, that the runtime has the fixes: no `finishedThreads`
  (0017), `os.cpu_count()` is half of the pool in the main thread and in a
  thread (0018), and a library is loaded while threads start that still load
  a library which needs another one (0019; two tiny wasm32 libraries inside
  the test file).
- **psutil** build 2: `cpu_count()` in the threads flavor is
  `os.cpu_count()` (at most the pool), no longer the cores of the machine
  capped by the whole pool: 2 instead of 4 with the default pool once the
  runtime is linked with emscripten-core build 16; unchanged with an older
  runtime.
- **xeus-r** 1.0.0 build 1, **xeus-octave** build 5, **xeus-lua** build 1,
  **xeus-sqlite** build 1, **xeus-nelson** build 2, **xeus-ocaml** build 2,
  **xeus-singular** build 2, **xeus-lfortran** build 1, **xeus-haskell-mhs**
  build 1, **xeus-pywrap** build 1, **r-main** build 1: linked again with
  emscripten-core build 16, nothing else changed (the build number is raised
  by hand: there are no migrations yet). These are the main modules (programs
  that load libraries, `-sMAIN_MODULE`) with a threads build from before
  build 16, found by looking into the threads packages on the channel: an old
  one has `PThread.finishedThreads.add` in its JavaScript. Each recipe has a
  test for that, which only says something in the threads flavor; xeus-r,
  the only one with a fixed pool of workers, is also checked for
  `PThread.numLogicalCores` (patch 0018). xeus-r and xeus-octave link their
  own main module against `libR.so` / `liboctave.so`: they do not need a new
  r-base or octave for this.
- **xeus-ocaml** build 2 (not on the channel before, so the number stays):
  the build failed with "Invalid checksum" for `menhirSdk.20260209`. dune
  (`dune pkg lock`, then `dune build`) downloads the archive of every OCaml
  dependency from the host its author chose, and since 2026-12-26
  `gitlab.inria.fr` answers a script with an html page ("Serveur occupé /
  Busy server", status 200) instead of the menhir archive; its sha512 is the
  one in the error. The archive itself and its checksum in opam-repository
  did not change. `build.sh` now rewrites the lock file after `dune pkg
  lock`: a file that is not on `github.com` is taken from the archive cache of
  opam (`https://opam.ocaml.org/cache/<kind>/<first two>/<checksum>`, the
  place opam itself downloads from, already used by `opam init` in this
  build). dune still checks the checksum. Files on `github.com` keep their
  url: the packages of dune's overlay repository (`ocamlbuild.0.16.1+dune`)
  are not in the cache. `raw.githubusercontent.com` goes to the cache too: it
  answered 503 once in the first run of the fix. The versions are still chosen at build time (`dune pkg
  lock` with the opam-repository of that moment): not changed here.
- **xeus-lfortran** build 1: patch `0004` (the module of a cell is built for
  shared memory in the threads flavor) is applied again. The file was there,
  but its line in `recipe.yaml` was taken out by a commit of the port
  workflow that wrote an older state of some recipes over newer ones
  (c941028, "run 46", after "run 55"). Build 0 on the channel was built with
  the patch; a rebuild from `main` failed 109 of 112 test cases in the
  threads flavor ("mismatch in shared state of memory").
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
- **pyjs** 7.1.0 build 3: linked again with emscripten-core build 17, nothing
  else changed. The smoke test of pyjs-dev checks both fixes in the threads
  flavor: 200 thread starts that fail with every worker in use do not grow
  the memory (0021), and a library that needs another one is loaded in a
  thread while two threads wait (0022). The other main modules with threads
  are not linked again yet, see `KNOWN_ISSUES.md`.

- **numexpr** (build 1): in a threads kernel `import numexpr` (and with it
  `import pandas`) ended the kernel: numexpr starts one thread per core at
  import and calls `exit` when `pthread_create` fails, and the pthread pool
  of pyjs has 4 threads. Patch: on emscripten one thread unless asked for
  more (`set_num_threads`, `NUMEXPR_NUM_THREADS`), at most 4
  (`NUMEXPR_MAX_THREADS`); a thread that cannot start is a `RuntimeError`
  (the threads started so far are given back, numexpr goes on with one),
  more than the maximum a `ValueError` (it was a line on stderr and a
  return value of -1). No threads flavor: as before, but
  `set_num_threads(2)` raises instead of ending the process. New test in the
  threads flavor with 4 free threads (see below), with pandas.
- **numexpr** (build 2): no thread numbers of our own any more. The default
  is numexpr's: one thread per core the runtime reports (2 in a kernel with
  its 4 threads), or `NUMEXPR_NUM_THREADS` / `OMP_NUM_THREADS`; the maximum
  is upstream's 64 (`NUMEXPR_MAX_THREADS`). What stays of the patch
  (renamed `0001-no-exit-when-a-thread-cannot-start`): a thread that cannot
  start is a `RuntimeError`; at import it is a warning and numexpr goes on
  with one thread. numexpr starts its threads at import and keeps them, so
  `import numexpr` (and `import pandas` when numexpr is installed) takes 2
  of the 4 threads of a kernel. The test says `NUMEXPR_NUM_THREADS=2` (its
  runtime reports 8 cores) and checks the default with the whole pool free.
- **scipy** (build 1), threads flavor in a kernel with 4 pool threads:
  - `scipy.fft`: every call raised `RuntimeError: thread constructor failed`
    (also `scipy.signal.fftconvolve`): ducc creates a pool of cores - 1
    threads at the first call, for any `workers`. `0006-Disable-threads`
    only hides meson's thread dependency. Patch 0020: ducc sees one
    hardware thread on emscripten, so its pool is empty and `workers` is
    clamped to 1. Its mutexes stay (`DUCC0_NO_LOWLEVEL_THREADING` would
    remove them, and Python threads share the plan cache).
  - HiGHS (`linprog`, `milp`): the first call started (cores + 1) / 2 - 1
    threads and kept them, so no Python thread could start afterwards.
    Patch 0019: one thread by default on emscripten.
  - `scipy.io.mmread` / `mmwrite`: one thread per core in each call (the
    upstream tests are skipped on wasm for that). Patch 0021: no threads
    on emscripten; they now work in both flavors.
  - New test in the threads flavor with 4 free threads.
  - Build 2, no fixed number where the library can live with a thread that
    does not start:
    - `scipy.fft`: the pool has ducc's own size again, the cores the runtime
      reports less one (`DUCC0_NUM_THREADS` / `OMP_NUM_THREADS` lower it): 1
      thread in a kernel with its 4 threads, made at the first transform and
      kept; `workers=2` or `-1` then uses 2 threads. Patch 0020 (replaces
      the old one): the pool takes the threads it gets, down to none
      (transforms then run on the calling thread). ducc's constructor
      throws and joins what it started, so trying again with fewer is safe.
    - HiGHS stays at one thread by default (patch 0019, reason rewritten):
      a thread that cannot start ends the program (the constructor of
      `HighsTaskExecutor` leaves the started `std::thread`s unjoined:
      `std::terminate`), and the threads are never given back. Upstream's
      rule, (cores + 1) / 2, is 1 as well for the 2 cores of a default
      kernel; the option `threads` still asks for more.
    - `mmread` / `mmwrite` stay without threads (patch 0021, reason
      rewritten): each call makes a pool of one thread per core, and its
      constructor (`task_thread_pool`) ends the program the same way when a
      thread does not start.
    - Tests: `test_scipy_threads.py` says `DUCC0_NUM_THREADS=2` (its runtime
      reports up to 8 cores) and expects one thread kept by `scipy.fft`;
      new `test_scipy_fft_no_thread.py` (every thread of the runtime busy
      at the first transform).
  - Build 3, the two fixed numbers left are gone; the causes are fixed:
    - HiGHS: patch 0019 (replaces the old one, the same as highspy's
      `0003`): the scheduler starts its threads first and takes the size of
      those that started. The default is upstream's again, a worker per two
      reported cores with the caller as one: no thread in a kernel, 1 kept
      with 4 cores. The option `threads` above what is free no longer ends
      the program: HiGHS does not solve (status 4) and its scheduler keeps
      every free thread (scipy cannot reset it).
    - `mmread` / `mmwrite`: patch 0021 (replaces the old one): the pool of
      each call (`task_thread_pool`) takes the threads it gets; with none
      the body is read / written on the calling thread, also in the flavor
      without threads. `PARALLELISM` is 0 again: a thread per reported core
      in each call, given back at its end.
    - Tests: the thread tests are in `test_scipy.py` (markers, `thread_pool`,
      `--pool 4 8/4`); they say how many threads each part keeps, that
      `scipy.fft` is faster with its threads, and how many threads `mmread`
      / `mmwrite` hold during a call. `test_scipy_no_thread_left.py` (own
      runtime) replaces `test_scipy_fft_no_thread.py`.
- Why these got through: the recipe tests run in pytester, whose runtime has
  a pthread pool of 16; a kernel has 4. `test_numexpr_threads.py` and
  `test_scipy_threads.py` first start threads that only wait until 4 are
  free (as `test_jax.py` does), then run.
- **pytester** 1.7.0 build 1: installs the browsers with
  `python -m playwright install` instead of `playwright install`. Two
  packages install `bin/playwright` (`playwright`: a link to its node
  `cli.js`; `playwright-python`: a Python entry point). On the linux runner
  the file sometimes started the python of an earlier test env, which was
  deleted by then (`exec: .../test_scipyMm9fJH/test_build_env/bin/python3.15:
  not found`); pytester went on without a browser and the test failed with
  "playwright browser chromium is not installed" (2 of 24 test entries in
  one run).
- **pytester** 1.7.0 build 5, **pyjs_code_runner** build 4: tests of the
  threads flavor run as in a kernel (`docs/development/threads.md`).
  - A pool of 4 threads instead of 16; `pytester --pool 4 8/4` runs the tests
    with other pools / core counts too. Patch `0003` of pyjs_code_runner
    passes options of the Module through instead of asking for 16.
  - The markers `threads`, `no_threads` and `in_thread` (the test runs in a
    new Python thread) and the fixture `thread_pool` (size, reported cores,
    free threads).
  - **numexpr** (build 5, only its tests changed): one test file that says
    how many threads numexpr keeps. **rapidfuzz**, **numba**: tests written
    for the pool of 16 take the pool of 4. **numpy**'s own test suite starts
    16 threads: `--pool 16`.

- **passagemath-*** (the 28 compiled packages besides objects, categories
  and modules): no skip for Python 3.15 any more; pip installs with
  `--ignore-requires-python` (the release says `<3.15`). None of them uses
  the C API that 3.15 removed; the patch is in passagemath-objects. Build
  numbers raised by one.

- **numba** (build 2), threads flavor:
  - By default as many threads as the runtime reports cores (2 in a kernel
    with its 4 threads; was `min(4, cores)`: the whole pool). No number of
    our own in numba: `NUMBA_NUM_THREADS` and the runtime's options decide.
  - With scipy installed the first `parallel=True` call waited forever
    (console: `could not load dynamic lib: .../scipy/linalg/_fblas...so`,
    `undefined symbol 'srotg_'`). numba imports `scipy.linalg` while it
    compiles and starts its threads in the middle of that; a new thread
    first loads all libraries of the program and failed at `_fblas` when the
    main thread went on meanwhile (with a pause after the start it works; a
    bug of the runtime, see "Known, not fixed yet"). `launch_threads` now
    waits until every thread ran a first, empty task.
  - `NUMBA_NUM_THREADS` above what the runtime has left waited forever (work
    was given to threads that did not exist): numba now uses the threads
    that did start and warns; with none it raises `RuntimeError`.
  - wasm32: a loop over an array inside `prange` (`out[i] = m[i].mean()`)
    failed with "Cannot cast range_iter_int64 to range_iter_int32":
    `ir_utils` used the 64 bit range types for intp (patch 0013).
  - New tests `test_threads.py` and `test_threads_more_than_free.py`, with
    scipy in the test environment and all but 4 threads kept busy.
- **numba** (build 3, only the tests changed): `test_threads.py` is in
  `test_numba.py` now (markers, `thread_pool`, `--pool 4 8/4`, scipy
  installed), and the tests set no number of threads. They say that the
  import and the compiler keep no thread, that the first parallel call
  starts a thread per core and keeps them (the iterations of a `prange`
  loop ran in exactly that many threads), that `set_num_threads` above it
  is a `ValueError`, and that Python threads get the rest and can call
  parallel code, one at a time. `test_threads_more_than_free.py`
  (`NUMBA_NUM_THREADS=64`): `RuntimeError` while Python has every thread,
  afterwards numba takes the whole pool and warns.
- **numba** (build 4), for umap-learn 0.6.1 (patches 0014, 0015):
  - wasm64 without threads: `n = a.shape[0]` with `n` declared `int32` in
    `locals` did not compile ("Storing i64 to ptr of i32"; upstream too, but
    only in serial code; pynndescent has it in parallel code, which is
    compiled as serial code here).
  - wasm32, threads flavor: `prange` over 64 bit bounds did not compile
    ("invalid cast opcode for cast from 'i64' to 'i32'").
  - without threads `get_num_threads()` and `set_num_threads(1)` raised "the
    runtime has no thread left"; the number of threads is 1 there.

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

- **mpsolve** (`mpsolve-static`): solves with a pool of threads.
  - The old recipe changed the source to "1 core", so there were never
    threads. Dropped; patch `0002` instead: the pool goes on with the threads
    that could be started, and without any the caller does the work (this is
    also what the flavor without threads does).
  - The `sed` edits of the grammar are patch `0001`.
  - Compiled with `-O2` (setting `CFLAGS` had dropped configure's default).
  - New test: solves two polynomials with both algorithms, with 3, 2, 1 and
    0 threads that can be started, and counts the threads.
- **gfanlib** (`gfanlib-static`): patch `0002`: `mixedVolume` goes on with the
  threads that could be started (it ended with an exception while the started
  threads used freed memory). Patch `0003`: the library was made with the `ar`
  of the build machine (empty on a Mac). Compiled with `-O2`. The test also
  computes a mixed volume, serial and with 4 to 0 threads that can be started.
- **macaulay2**: with threads (the old recipe took them out).
  - About 40 `sed`/`awk` edits are now patch `0001` (build) and `0002`
    (threads). The generated `__prepare()` calls in `main.cpp` are gone:
    upstream's constructors work once nothing can collect before `main`.
  - `gc_malloc.c` stands in for libgc, whose collection had to be switched off
    (it cannot see local variables) and which is not safe with threads here.
  - Threads: the interpreter stays in the main thread; `schedule` runs tasks
    in as many threads as there are cores, or fewer if they do not start (it
    aborted). Without threads `schedule` gives Macaulay2's own error. TBB and
    the `cytools` code have threads too.
  - Memory starts small and grows (was 2 GB from the start).
  - The large files are only in `bin/macaulay2/` (were in `bin/` a second
    time, under the same names as those of macaulay2-vanilla). The page's
    files are pinned to a commit.
  - In a page a pool of 4 workers starts with the program
    (`Module.pthreadPoolSize`). With 2 cores the task threads, TBB and mpsolve
    ask for 5 threads at the same time; mpsolve goes on with those it gets.
  - New tests: known results for each large library; two tasks that wait for
    each other; both in node and in Chromium.
- **cocoa5**
  - Normaliz, Frobby, gfan and GSL were found, but none of them was in the
    interpreter: `normaliz-static` brings `cocoalib-static`, whose headers
    (without these libraries) came before those of the source. `$PREFIX/include`
    is `-isystem` now.
  - The `sed` edits of configure are patch `0001`; the version of Normaliz is
    asked from the library. The header of gfanlib is not changed any more.
  - Patch `0002`: the interpreter prints its prompt itself. Upstream does it in
    a thread, the only one outside the Qt GUI. Tried with threads: it never
    came, as the thread's output waits for the main thread, which reads.
  - `EXIT_RUNTIME=1`: output without a newline at the end was lost. No JSPI:
    the page's input blocks the worker. Memory starts at 128 MB (was 512).
  - New tests: the 42 tests of the interpreter that upstream has, one function
    of each library, a session that types when the prompt is there.
- **macaulay2-vanilla**: as macaulay2, with its build script and tests (the
  folder is a source of the recipe). Only the patches are its own.
- **onetbb** (`onetbb-static`) 2023.2.0 -> 2023.3.0 from the old repo
  (`emforge port update`): version and checksum only. Ours on top: the test
  program was a Release build, so every `assert` in it was empty and it
  could not fail; it now undefines `NDEBUG`. With the asserts on,
  `max_concurrency == 1` holds only without threads (the threads flavor
  reports the cores of the machine under node). Nothing depends on it. What
  oneTBB does when a worker thread cannot start is still not checked
  (KNOWN_ISSUES.md).
- **onnxruntime** (`onnxruntime-cpp-static`): new file
  `patches/dawn-emscripten-forge.patch`, a patch for Dawn (onnxruntime
  downloads it for the WebGPU provider while configuring). `build.sh` adds
  it to the last of onnxruntime's own Dawn patches, so it is applied with
  them. Two changes:
  - Dawn generated the WebGPU struct layouts for both pointer sizes
    (`gen_struct_info.py`, once with `--wasm64`), and the wasm32 compiler
    package refuses `-sMEMORY64=2`. Now only the layout for the target is
    generated; the JS library gets it in both slots. The other slot is only
    read when linking for the other pointer size, which this package is not
    for. (On wasm64 both were already 64-bit: `EMCC_CFLAGS` has `-m64`.)
  - `webgpu.cpp` (emdawnwebgpu) uses `std::string` without `<string>`; the
    libc++ of emscripten 7 no longer brings it in through other headers.
  C++ is compiled with `-include vector` (`mlas/lib/qlutgemm.cpp` uses
  `std::vector` without the header). `ninja -k 0`, so a failed build shows
  every error.
  The test fails when the model is missing or the session cannot be created
  (it printed "passed" before), and it runs the model (it stopped before
  `Run()` for models with `past_key_values` inputs, which this one has).
  More changes:
  - The threads flavor is built with
    `onnxruntime_ENABLE_WEBASSEMBLY_THREADS=ON` (it was `OFF` in both
    flavors). The flavor's `-pthread` alone already switched onnxruntime to
    its threads behaviour (sessions use the thread pools of the env, so
    `CreateSession` failed after a plain `CreateEnv`: "the env must be
    created with the CreateEnvWithGlobalThreadPools API"), but MLAS was
    compiled without the pools. The test creates the env with global thread
    pools (4 threads) in that flavor, as onnxruntime's own web build does,
    and checks that the pool's threads run.
  - `onnxruntime-wasmConfig.cmake`: `-sSTACK_SIZE=5MB` in the link options
    of the target (`Run()` overflows emscripten's 64 KB: "memory access out
    of bounds"; onnxruntime's own web build uses 5 MB), and
    `-sDEFAULT_PTHREAD_STACK_SIZE=131072` in the threads flavor (also from
    onnxruntime's web build). The file was in the recipe twice (unused file
    and a heredoc in `build.sh`); `build.sh` now installs the file.
  - The test also runs in headless Chromium with the software GPU
    (`tests/browser_test.py`, playwright; linked with `-sJSPI=1`): the model
    on the CPU provider, then on the WebGPU provider, and the logits must
    agree (largest difference seen: 2e-5). It fails when there is no WebGPU
    adapter or when the WebGPU provider gets no node of the model (read
    from onnxruntime's "Node placements" log). It checks the values (finite,
    not constant), not only the shape.
  - The test no longer downloads `model_fp16.onnx` (never used: the fp32
    model is always there).
- **maturin** 1.15.0 to 1.17.1. 1.17.0 refused the cross python that pip
  runs in ("venv/cross/bin/python is not a valid python interpreter"), so
  every wasm package built with maturin through pip failed (hypothesis,
  grobx): since PyO3/maturin#3384 the interpreter given for a cross build is
  checked against the host, and a crossenv python reports the target. New
  patch `0002` checks it against the target again, as 1.15.0 did. Patched in
  maturin, not in `cross-python`: the cross python did not change, maturin's
  own PEP 517 backend passes it, and the alternative
  (`MATURIN_PEP517_ARGS=--interpreter ...` in an activation script) is lost
  in every recipe that sets that variable (grobx).
- **maturin-test** (new, wasm): the test maturin's own recipe cannot have. A
  native package's test environment has no wasm Python and no cross python,
  so the test there calls `maturin build` directly and passed with 1.17.0.
  maturin-test builds the same small pyo3 project
  (`maturin/tests/pyo3test`) through pip with the cross python and imports
  it. maturin lists it in `extra: test-with`, so the check of every pull
  request that changes maturin builds it with the new maturin. So automatic
  updates of maturin are on again (`allow: none` removed).
- **expat** 2.11.0 (version update, 2026-12-26): the three patches are now
  two. The `configure` of 2.11.0 comes from a libtool that knows emscripten,
  so most of `0001-Enable-shared-libs.patch` is gone. Two things in it are
  still wrong and stay patched: the deplibs check (without it `-lm` is
  dropped and no shared library is built at all), and the link with
  `-sSIDE_MODULE=2`, which gives a `libexpat.so` that exports nothing but
  `__wasm_call_ctors` (now `-sSIDE_MODULE=1`: the 88 `XML_*` functions).
  `generic-testing` passed that empty library, so the `libexpat` test also
  looks for `XML_ParserCreate` in the file.

## Fixed before porting

Old recipes that do not pass unchanged get our fixed version in `prefixed/`
(see `prefixed/README.md`); the port run takes it from there. One line
per recipe: what was wrong, what the fix is.

- **thrift, soplex, cgal-cpp, cadabra2, arrow**: asked for `boost-headers`
  (cadabra2: `boost-config`, `boost-core`, ...), packages no recipe builds
  any more; it is `libboost-headers`.
- **thrift**: `python` in host of the Python output; the test's cmake call
  passes `${CMAKE_ARGS}` (wasm64).
- **cgal-cpp**: was `noarch: generic` in a wasm folder; now a normal package
  built once for both ABI flavors (header-only), through `emcmake cmake
  ${CMAKE_ARGS}`. Its test brings a stand-in `BoostConfig.cmake`
  (`tests/boost`): CGAL's cmake files look for Boost in config mode and
  `libboost-headers` ships no cmake files. Users of CGAL's cmake files need
  the same until it does.
- **cadabra2**: `python` in host.
- **libcadabra2** (`libcadabra2-static`): no Python (patch `0001`; the library
  does not use it and was built once per Python version). Two installed
  headers included pybind11, so no program could include `cadabra2++.hh`
  (same patch). Licence `GPL-3.0-or-later`, as `cadabra2`. New test: upstream's samples with known
  results. No threads in either flavor: the two loops that can be parallel
  need the C++17 execution policies, which libc++ on emscripten lacks.
- **arrow**: `python` in host of `pyarrow`; the `cmake --version` warm-up.
- **duckdb** (`python-duckdb`) 1.5.2 -> 1.5.3, from the old repo with
  `emforge port update`, nothing of ours on top. The old repo dropped
  `emscripten-scheduler.patch` (1.5.3 checks `__EMSCRIPTEN__` itself) and
  the last hunk of `emscripten-python-target.patch`. Both flavors still
  build with `DISABLE_THREADS=ON`: the threads flavor starts no threads.
  Nothing depends on it.
  1.5.3 -> 2.0.1 (version update, 2026-12-26): 2.0 has another build
  (nanobind instead of pybind11, the numpy headers, its own build backend).
  Both patches are gone (`emscripten-python-target.patch` was for pybind11,
  the thrift `operator==` is upstream). `nanobind >=3.0` and `numpy` in
  build, `numpy` in host (so numpy is a run requirement now, from its run
  export); `nanobind_DIR` is passed to cmake (it only looks in the host
  prefix); `wheel.py-api=""`: the full Python API, one build per Python
  version as before (upstream's default is one stable ABI wheel). Threads
  as before (`DISABLE_THREADS=ON` in both flavors).
  Build 1 (tests only): `test_duckdb.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a query in a Python thread, that
  `threads` is 1, that more is an error (`NotImplementedException ...
  compiled without threads`) and no thread is taken, and that every thread
  of the pool can query one database with a cursor of its own.
- **keyring, requireit, pysoundfile, zarr**: were `noarch: python` (so no
  `python_abi` pin, which generic-testing refuses); built once per Python
  with `cross-python`, as `ipython` is. **keyring**: no `entry_points` (the
  script cannot run here).
- **pysocks**: `setuptools` in build (pip tried to download it);
  `cross-python_${{ target_platform }}`; `python` without a version in host.
- **aiohttp**: patch `0001`: llhttp's code path for a standalone wasm module
  (callbacks imported from JavaScript, `wasm_on_message_begin`, ...) is off
  on emscripten; loading `_http_parser` with all symbols bound failed with
  "undefined symbol". C compiler, `pip`, `setuptools`, `pkgconfig` in build
  (no downloads from PyPI), `python` in host and run. The test checks that
  the compiled parser and writer are the ones in use.
- **awkward-cpp**: `build.sh` did not use the recipe's `overwriteProp.cmake`,
  so `_ext.so` was no side module ("need the dylink section to be first");
  `pybind11` from the build environment; the `cmake --version` warm-up.
- **libheif, leveldb, sparrow-ipc**: cmake calls (libheif: the build too, the
  others: the test) pass `${CMAKE_ARGS}`; on wasm64 the cmake config files
  claimed 4-byte pointers or were refused.
- **sentencepiece**: `protoc` in build was 7.36, our `libprotobuf-static`
  is 7.37 (generated code did not compile); now `libprotobuf 7.37.*`.
- **protobuf** (the Python package) 7.37.1 (version update, 2026-12-26):
  the test only imported `google.protobuf.descriptor`. It now also checks
  that the compiled implementation is used (`api_implementation.Type()` is
  `upb`), round trips `Timestamp` and `Struct` (binary and JSON) and
  64-bit integer fields. No recipe here requires `protobuf`; it is the
  same version as `libprotobuf-static` (7.37.1).
- **libgdal-core**: compiled with `-include cstdlib`: gdal calls
  `std::strtoull` and friends without including `<cstdlib>`, which the
  libc++ of emscripten 7 no longer brings in through other headers. C++
  compiler listed in every output; the static build and the test build pass
  `${CMAKE_ARGS}` (wasm64).
- **hypothesis, lakers-python, pylibjpeg-rle, safetensors, tiktoken**: as
  rpds-py (`${{ compiler("c") }}`, `python` in build and host, `pip`,
  `${PIP_ARGS}`, `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR` / `PYO3_CROSS_LIB_DIR`).
- **Fortran-only static libraries** (lapack, slicot): in the threads flavor
  nothing in them was compiled for threads, because `-pthread` reaches emcc
  (`EMCC_CFLAGS`) but not flang (generic-testing: "pinned to pthreads_* but
  no library was compiled with -pthread"). `build.sh` adds
  `-Xflang -target-feature -Xflang +atomics` (and `+bulk-memory`) to `FFLAGS`
  when `EM_FORGE_THREADS` is set. Since flang build 1 the activation does
  that itself, so these lines in the `build.sh` of lapack and slicot can go
  (the flags are only doubled until then).
- **lapack** (`libblas-static`, `libcblas-static`, `liblapack-static`): the
  flang flags above. New test: a C program solves a system with `dgesv` and
  checks it with `dgemv` and `ddot`, in node.
- **slicot**: the flang flags above.
- **arpack**: `compiler('fortran')` instead of `llvm-toolchain_<platform>`
  (not on our channel; needs flang build 1, which compiles its COMMON
  blocks). cmake gets `${CMAKE_ARGS}`. `test.sh` (it only set the other
  toolchain up) is replaced by a C program that computes eigenvalues with
  `dsaupd_` / `dseupd_`, in node. Not through arpack's C interface
  (`arpack.h`): see "Known, not fixed yet".
- **r-igraph**: no `llvm-toolchain_<platform>` (it has no Fortran of its own;
  the other linker was only needed for the old arpack). New test:
  `eigen_centrality`, which goes through arpack. `sed -i.bak` (macOS).
- **octave**: `compiler('fortran')` instead of `llvm-toolchain_<platform>`;
  `flang.sh` calls our flang, and the linker and `llvm-ar` of emscripten are
  used. Not built yet.
- **octave** build 4: linked again with emscripten-core build 16, nothing
  else changed (the build number is raised by hand: there are no migrations
  yet). `octave-cli` is a main module with a threads build from before
  build 16; a test checks, in the threads flavor, that it no longer has
  `PThread.finishedThreads.add`. It has no fixed pool of workers, so the
  core count of build 16 does not apply. No other package needs a rebuild:
  the octave packages pin the version of octave (`x.x`), not its build, and
  xeus-octave links its own main module.
- **suitesparse**: with threads its one program (`suitesparse_mongoose`) is
  linked with `INITIAL_MEMORY` instead of `INITIAL_HEAP` (emcc: "INITIAL_HEAP
  is currently not compatible with IMPORTED_MEMORY").
- **cvxopt** (new): linked with `--fatal-warnings`: a function declared
  otherwise than it is defined (BLAS, LAPACK, SuiteSparse, GLPK, ...) is only
  a warning of wasm-ld and stops the program when it is called. `CFLAGS` is
  unset instead of set to Python's flags (the same result, both platforms).
  Tests added: complex matrices, cone programs, threads.
- **petsc**: `python >=3.12` in build of `petsc-static` (only a build tool
  there; `petsc-static` was built once per Python, which `emforge verify`
  refuses). The automatic port fix does not see it because the recipe also
  has `petsc4py`.
- **fplll, ppl, linbox, eclib, fflas-ffpack**: a missing standard header.
  The libc++ of emscripten 7 no longer brings in `<type_traits>`,
  `<functional>` and `<exception>` through other headers, so
  `std::result_of` (fplll `thread_pool.hpp`), `std::mem_fun_ref` (ppl
  `Powerset_inlines.hh`, `Pointset_Powerset_inlines.hh`), `std::terminate`
  (linbox `matpoly-mult-fft.h`, `order-basis.h`; fflas-ffpack
  `rns-double-recint.inl`) and `std::function` (eclib `mat.cc`, through
  `templates.h`) were not declared. One patch per recipe adds the include;
  all but eclib's `mat.cc` are installed headers, so users of the packages
  had the same error. **fflas-ffpack**: build 1 (linbox includes its
  header). The same cause as boost-cpp above.
- **gf2x**: no compiler of the build machine. `configure` wanted one
  (`CC_FOR_BUILD=cc`) and checked it with a program that calls `exit()`
  without a declaration, which gcc 14 and clang refuse. It is only used for
  the tuning programs in `src/`; the two macros are taken out of
  `configure.ac` and `src/` and `tests/` are not built (`SUBDIRS`). New
  test: multiplies two polynomials.
- **ecm**: only the library and `bin/ecm` are built (`noinst_PROGRAMS=`).
  `LucasChainGen`, which is not installed, did not link with threads
  ("initial memory too small, 1633125152 bytes needed": its static data
  against the fixed initial memory of a threaded build). New test: P-1
  factors a number with `bin/ecm` in node. Build 1: the test showed that
  `bin/ecm` stopped at once in both flavors (gmp, next entry).
- **gmp** (build 1): `gmp_sscanf` works. It stopped with "RuntimeError:
  function signature mismatch": two callbacks of the string scanner are
  called through a pointer of another type than they have (`step` is
  `void`, called as returning `void *`; `unget` is `void`, called as
  returning `int`), which wasm does not allow. A patch makes the types
  equal. New test: big number arithmetic and `gmp_sscanf`. Packages that
  link `libgmp.a` and scan strings with it only work after a rebuild (ecm
  is rebuilt; no other was looked for).
- **msolve**: the source comes from the GitHub release
  (`algebraic-solving/msolve`); `msolve.lip6.fr` does not answer. The file
  there has another checksum than the one from lip6 had (both are release
  tarballs of 0.11.0; the lip6 one could not be fetched to compare).
- **passagemath-primesieve-primecount**: as the rule for every ported
  Python package (`python` in build and run, `${PYTHON}`, `${PIP_ARGS}`).
  The test computes `prime_pi` and `nth_prime` (it only imported).
- **sympow**: the threads flavor is built with `-Wno-js-compiler`. Its
  `Configure` tries every flag with `-Werror`, and each threaded link warns
  (see "Known, not fixed yet"), so it found no usable flag ("moving to 21st
  century and adding GNU feature are denied").
- **ppl**: `gmp-static` is a run dependency (`ppl.hh` includes `gmpxx.h`;
  found by the new test, which builds a polyhedron and maximizes over it).
  `build.sh` stops at the first error (`set -e`).
- **passagemath-environment** (with **passagemath-abi**),
  **passagemath-setup**, **passagemath-repl**: no generic-testing test. They
  stay `noarch` (python / generic): every compiled passagemath package needs
  them in its build environment, on the build machine, so they cannot be
  emscripten packages; and generic-testing refuses a `noarch: python`
  package ("depends on python but not on python_abi"). They need an entry in
  `noarch_allowed` (`emforge lint`). They are skipped in the wasm64 pass
  (`skip: host_platform == "emscripten-wasm64"`): `port try` builds a recipe
  once per wasm platform, and the second build of the same noarch file
  failed ("hash mismatch when extracting ... passagemath-abi": the package
  cache had the first one under that name).
- **every compiled passagemath package but objects, categories and
  modules**
  (10.8.16): not built for Python 3.15 (`skip: match(python, ">=3.15")`).
  The release says `python <3.15` ("requires a different Python: 3.15.3 not
  in '<3.15,>=3.11'"). No release for 3.15 yet (10.8.18rc1 still says
  `<3.15`; only the 11.0 alphas say `<3.16`).
  **passagemath-objects, passagemath-categories, passagemath-modules**
  (trial): built for Python 3.15 too, with `pip install --ignore-requires-python`. objects needs
  `python-3.15.patch` (passagemath's own code, two causes): `weak_dict.pyx`,
  `coerce.pyx` and `coerce_dict.pyx` call `PyWeakref_GetObject` /
  `PyWeakref_GET_OBJECT`, which Python 3.15 no longer has ("undeclared
  function"): a new header defines them for 3.15 on top of
  `PyWeakref_GetRef`, as Python 3.14 had them (a borrowed reference,
  safe only while the GIL is held, as it always was); and `atexit.pyx` called
  `_PyInterpreterState_GET()`, which in 3.15 reads a variable python does
  not export ("undefined symbol '_Py_tss_interp'" when the module is
  loaded): now `PyInterpreterState_Get()`. categories and modules need no patch.
  The tests of objects and categories now also fill and empty a `WeakValueDictionary`, `MonoDict` and
  `TripleDict` around `gc.collect()`, use `restore_atexit`, convert Python
  integers and ask the coercion model for its maps; the test of modules computes with
  matrices, vector spaces and real and complex fields (it only imported).
  **passagemath-objects**: the test also compares two categories (it only
  imported). **passagemath-categories**: `python-sqlite3` in run
  (`sage.all__sagemath_categories` imports `sage.databases.sql_db`:
  "No module named '_sqlite3'"); the test also computes in ZZ and QQ.
  **passagemath-graphs**: `python-ssl` in run (`sage.graphs.isgci` imports
  `ssl`: "No module named '_ssl'"); the test also builds the Petersen graph.
  **passagemath-m4ri-m4rie**: `-Wl,--allow-multiple-definition`
  (`pkg-config --static` names libz three times, and a side module takes
  the whole archive each time: "duplicate symbol: deflateInit_").
  **passagemath-lcalc**: `-lpari` (liblcalc.a is built with pari, the
  extension linked only lcalc: "undefined symbol 'avma'" when it is
  loaded); the test also finds the first zero of the zeta function.
- **pynormaliz**: `flint` was twice in the libraries the build script adds
  to `setup.py` (wasm-ld: "duplicate symbol: flint_malloc", ...: a side
  module takes the whole archive each time), and libeantic.a has a few
  functions that flint 3 has too (`-Wl,--allow-multiple-definition`). The
  test computes a Hilbert basis (it only imported).
- **cocoalib**: compiled with `-include iterator` (`std::back_inserter` in
  `SparsePolyOps-vector.C` without `<iterator>`; the missing-header cause
  above). The Makefiles called the `ar` of the build machine; now `emar`
  (on macOS `libcocoa.a` came out with 96 bytes, and the old test only
  checked that the file exists). New test: a program multiplies polynomials
  in QQ[x,y], in node.
- **libbrial**: compiled with `-include ctime` (`std::time` in
  `interpolate.cc`). `libboost-headers` is a run dependency (`polybori.h`
  includes boost headers). New test: a program computes in a Boolean
  polynomial ring, in node.
- **palp**: linked with `-sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=16mb`, and
  with `-sINITIAL_MEMORY=256mb` in the threads flavor. No program of the old
  package ran: "Aborted(OOM)", then "memory access out of bounds" (large
  arrays on a 64 kB stack); with threads it did not link ("initial memory
  too small, 48249424 bytes needed"). New test: `poly.x` counts the lattice
  points of a triangle and of its dual, in node (before: file checks only).
- **snappy-manifolds, spherogram, snappy-computop, fpylll**: `python` in
  host. **snappy-manifolds**: `python-sqlite3` in run (its censuses are
  sqlite databases). **fpylll**: `${PIP_ARGS}`; the test reduces a lattice
  basis with LLL (it only imported).

- **python** (build 14): new output **`libpython`**: `lib/libpythonX.Y.so`,
  all of `libpythonX.Y.a` and the static libraries it needs linked as one
  emscripten side module (`-sSIDE_MODULE=1`, in `build.sh`). A main module
  without Python loads it with `dlopen` and finds the C API with `dlsym`
  (R's reticulate, see below). It pins `python` of the same build exactly;
  it is not part of `python` or `libpython-static`. `libpython_shared.c` is
  linked into the `.so` only: a hidden copy of musl's `__default_guardsize`
  (`ceval.c` reads it; a side module cannot import a hidden symbol of the
  main module's C library), and an `ioctl()` that calls CPython's own
  `__syscall_ioctl` (it accepts `FIOCLEX`; with the C library in the main
  module CPython's function was never called and no file could be opened).
  It is linked with `-mno-extended-const`: on wasm64 emscripten turns the
  extended-const feature on, the linker then writes several data segments,
  and Binaryen (`wasm-opt --post-emscripten`) stops with "Segment data not
  found between symbols __start_em_lib_deps ..." for any side module that
  has `EM_JS_DEPS` (5 lines of C reproduce it; not reported upstream yet).
  CPython's `__syscall_umask` / `__syscall_getuid32` are not used in the
  `.so` either, on purpose: `os.getuid()` and `os.umask()` say what the main
  module's C library says, the same as for the program that loaded Python.
  The main module must be linked like R's: `-sMAIN_MODULE=1`, wasm
  exceptions and wasm longjmp, a stack of some MB, libc++. Test
  (`libpython_test/`): a C main module without Python, with R's link flags,
  loads the library and runs Python scripts in node (trampoline calls with a
  mismatched signature into the main module, files and ioctl, ctypes with a
  callback, sqlite3 as a side module of the side module's Python; with
  threads: trampoline calls and ctypes callbacks in threads).
- **python** (build 14), call trampoline: patches `0017` (robust setup),
  `0019` (threads) and `0014` (wasm64) are replaced by one,
  `0017-emscripten-trampoline-static-and-shared-libpython.patch`, used by the
  static and the shared library. The dynamic linker evaluates an EM_JS
  function of a side module as `(args) => BODY`, so JS after the body (as
  upstream has it: a second function and `addOnPreRun`) cannot be loaded, and
  one EM_JS function cannot call another by name. Now the setup is a C
  constructor that calls one plain EM_JS function, also once per thread
  (what `0019` did); the bytes of the trampoline module are a C array
  (patch `0020`, for `prepare_external_wasm.py`; a copy in `patches/3.15`
  because the file moved) instead of a second EM_JS function. Nothing is
  exported for it any more (`_PyEM_SetTrampoline` is gone).
- **libffi** (build 2): patch `0001`. Its JS helper `unbox_small_structs` was
  an EM_JS function that two other EM_JS functions called by name, which only
  exists in a static link: the first ctypes call in `libpythonX.Y.so` failed
  with "unbox_small_structs is not defined". It is a macro with a JS function
  expression now, part of both callers. To be sent upstream.
- **r-wasm-tester** (0.7.0): `RTESTER_MOUNT_PYTHON=1` copies
  `lib/pythonX.Y` and `lib/libpythonX.Y.so` into the virtual `/lib`
  (reticulate); `RTESTER_NO_HOST_COMMANDS=1` empties node's `PATH`, so
  `system()` finds no program of the build machine, as in a browser.
- **r-reticulate** (1.46.0, new here, not a port of the old recipe): from
  the CRAN source with three patches, instead of the fork
  `DerThorsten/reticulate` (branch `web-reticulate-py314`). It loads
  `lib/libpythonX.Y.so` with `dlopen`, as reticulate does on every other
  platform, in the normal R. `libpython` is a run requirement (it brings
  `python`); there is no Python in build or host (reticulate has its own
  declarations of the C API), so there is one build for all Python versions
  and the installed `libpython` decides which one runs. The patches:
  - `0001`: Python's configuration comes from the files of the environment
    (`<prefix>/lib/libpythonX.Y.so`, prefix from `PYTHONHOME`,
    `RETICULATE_PYTHON` or `R_HOME`) instead of from running
    `python config.py`: R cannot start a process. `Py_ssize_t` is `int` on
    wasm32.
  - `0002`: what would create, change or select a Python environment
    (`py_install`, `virtualenv_*`, `conda_*`, uv / `py_require`'s
    environments, `use_python` and relatives when required) stops with a
    clear error. Nothing is removed.
  - `0003`: a Python int that does not fit an R integer (2^31 or more)
    becomes an R double. On wasm32 it left a Python exception set; on wasm64
    it was cut off to 32 bit and arrived as NA. On wasm32 numpy's int32
    arrays are R integers again.
  `LICENSE` is the file of the repository's `v1.46.0` tag (the CRAN source
  has none, R ships no Apache-2.0 text). The test starts Python through the
  public API with nothing configured (conversions, callbacks both ways,
  numpy, errors, sqlite3). `r-testthat` and what it needs are not ported,
  so reticulate's own test suite is not a recipe test.
  1.48.0 (version update, 2026-12-26): `0003` is gone, 1.48.0 has both
  parts (`py_long_as_int` with `PyLong_AsLongAndOverflow`; `NPY_LONG` is an
  R integer where a C long has 32 bit). `0002`: the check in `uv_binary()`
  moved with the function from `R/py_require.R` to `R/uv.R`. The test
  expects `py_eval("[1, 2**40]")` as the double vector `c(1, 2^40)`, which
  is what 1.48.0 returns for a list of ints with one that does not fit an R
  integer (1.46.0: a list of an integer and a double).
  Gone compared with the old repo (none of it was ported to this repo, so
  nothing is deleted here): `python-dev` and `numpy` in host and a build per
  Python version; the run requirements `r-py` and
  `r-main-module-abi * *static_libpython*`; the constraint on `xeus-r`.
  What the old repo had only for this and what need not be ported:
  the `RPY` executable (r-base patch `0015` and output `r-py`), the
  `static_libpython` variants of `r-main` and `xeus-r` (with xeus-r patch
  `0001-Set-python-libs-from-env`), the marker package `r-main-module-abi`,
  the variant key `r_main_module_static_libpython`, and `run_r_test --rpy`
  (`USE_RPY` in `Rtester.js`, still there).
- **fps-kernel-web-worker, spatialgeometry**: were `noarch: python` (no
  `python_abi` pin, which generic-testing refuses); built once per Python
  with `cross-python`, as keyring is.
- **endf**: `cross-python_${{ target_platform }}` (was `_emscripten-wasm32`),
  C compiler, `python` and `pip` in build, `python` in host ("Version
  mismatch: host=3.14, build=3.15"); `build.sh` no longer turns threads off
  (`-s USE_PTHREADS=0`).
- **bcrypt, rustworkx**: as rpds-py and tiktoken (`${{ compiler("c") }}`,
  `python` in build and host, `setuptools`,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR`); bcrypt's module had no
  `PyInit__bcrypt`. **rustworkx**: `numpy` in host.
- **rustworkx** (build 1): on emscripten upstream makes the thread that
  imports rustworkx the only worker of rayon's pool (`num_threads(1)
  .use_current_thread()`, written for Pyodide, which has no threads). In
  the threads flavor a parallel function (`distance_matrix`,
  `floyd_warshall_numpy`, `all_pairs_dijkstra_*`, `betweenness_centrality`,
  ...) called from any other Python thread then waited for that worker
  forever, with the GIL held: the whole runtime stopped (seen: import on
  the main thread, call in a `threading.Thread`). Patch
  `0001-rayon-pool-of-the-threads-that-start.patch` (`src/lib.rs`): at
  import it counts how many threads can be started, up to rayon's own
  default (one per reported core, or `RAYON_NUM_THREADS`), and makes the
  global pool with that many; only with none (no thread left, or the
  flavor without threads) it is the importing thread as before. rayon
  itself fails for good when one of its threads does not start, hence the
  count first. Tests: `thread_pool` (also 8 threads and 4 cores), first
  import in a thread, calls from the main thread and from Python threads;
  two more files, each in a runtime of its own, for `RAYON_NUM_THREADS=64`
  and for an import with no thread left. Measured: 2 threads kept from
  import on with 4 / 2, 4 with 8 / 4. Also `python` in build: the Python
  3.15 build stopped at "Version mismatch: host=3.15, build=3.14".
- **r-quanteda, r-sweater**: C and C++ compiler both listed;
  **r-sweater**: `cross-r-base ==${{ r_base }}`.
- **r-main**: only the plain R front-end: no `static_libpython` variant, no
  variant key `r_main_module_static_libpython`, no dependency on the marker
  package `r-main-module-abi` (see r-reticulate above; without the key the
  old recipe does not render). `make` in build; generic-testing as a test.
  **r-main-module-abi** is not ported: nothing here needs it.
- **v86, xeus-haskell-ghc-runtime**: `${{ compiler('c') }}` in build, only
  for the `emscripten-abi` pin that a package with `.wasm` files must have
  (`emforge verify`, generic-testing). Their `.wasm` files are not built
  with emscripten (rust for `wasm32-unknown-unknown`; GHC's WASI tools), so
  both flavors hold the same files.
- **x11-wasm**: compiled with `-pthread` and told its users to link with
  `-pthread -sPROXY_TO_PTHREAD` in every build. Now only the threaded
  flavor does (the compiler adds `-pthread` there by itself);
  `share/x11-wasm/link-flags.txt` of the normal flavor has the
  single-threaded flags. The test links the threaded program in the
  threaded flavor only, and one with the flags of `link-flags.txt`.
- **libghostty-vt**: in the threaded flavor zig compiles with
  `-Dcpu=baseline+atomics+bulk_memory` (wasm-ld: "--shared-memory is
  disallowed by ... ghostty-vt-static_zcu.o because it was not compiled with
  'atomics' or 'bulk-memory' features"). Build number 1: the channel has
  `libghostty-vt-dev` build 0 of an earlier port run whose other packages
  failed; `build` copies it into the output folder, the new build replaces
  the file and the test then fails with "hash mismatch" (the index still
  has the old checksum). `CFLAGS` without a bash array.
- **xeus-lfortran** (second try): the cell's module also defines and
  exports `_emscripten_tls_init` ("tlsInitFunc is not a function").
- **xeus-lfortran**: patch `0004`: in the threaded flavor the module
  compiled for each cell is built for shared memory too (`+atomics`,
  `+bulk-memory`, `wasm-ld --shared-memory`); loading it failed with
  "mismatch in shared state of memory" (109 of 112 test cases).
  0.71.0: patch `0002` (float128 on wasm64) is dropped, upstream handles it.
- **xeus-octave** 1.0.0: patches `0001` (libraries) and `0003` (C++17) are
  upstream now; `0002` stays.
- **octave-statistics**: two demo texts are not installed
  (`demos/prob.BetaDistribution.a`, `demos/prob.GammaDistribution.a`: the
  demos of the property `a`). generic-testing took them for static
  libraries ("llvm-readobj: The file was not recognized as a valid object
  file"). Build 1 installs them again: generic-testing 0.5.0 build 1 no
  longer takes them for libraries.
- **generic-testing** (0.5.0 build 1): only a `*.a` file that is an `ar`
  archive is checked as a static library (old repo 8978), and only such a
  file counts as compiled for the `emscripten-abi` pin check (ours). Taken
  by hand: `port update` also wanted to undo everything that is only here
  (the bitcode and thread checks in `check_lib.py`, their tests, the help
  text of `--allow-pthread`), because the commit recorded in `ported.json`
  was a pull request branch of the old repo that already had some of it.
- **octave-image**: `playwright` in the requirements of the xeus-tester
  test. In the threads flavor xeus-octave only runs in a browser
  (xeus-tester: "the kernel is built with threads and only runs in a
  browser: add playwright to the test requirements"); the other flavor
  passed in node.
- **octave-dynare**: the preprocessor is compiled with `-include iterator
  -include algorithm` (`std::inserter` in `ModFile.cc`, `std::move_iterator`
  in `EquationTags.hh`, `std::ranges::equal` in `macro/Expressions.cc`,
  used without their headers). In the threads flavor the objects it takes
  out of emscripten's libraries come from the threaded ones
  (`libc++-mt-legacyexcept.a`, `libc-mt.a`; wasm-ld: "--shared-memory is
  disallowed by cxxshim/atomic.o because it was not compiled with 'atomics'
  or 'bulk-memory' features").
- **passagemath-symbolics**: C++ compiled with `-include ctime`
  (`sage/symbolic/ginac/sum.cpp`: "no member named 'time' in namespace
  'std'").
- **passagemath-homfly** (new in the old repo, 9341): 10.8.16, the version
  of the other passagemath packages here (the old repo has 10.8.17, and
  `passagemath-abi` must match). `--ignore-requires-python` and no version
  updates by the bot, as passagemath-nauty. No run dependency on
  `libhomfly-static`: the library is linked into the module.
- **libopus** (new in the old repo): static only, no thread code.
  Built from the release archive, as libogg. `sed -i.bak` in the script (works on macOS too). The test encodes and
  decodes a second of stereo sound and compares it. It is linked with
  `-sSTACK_SIZE=2mb`: opus has its buffers on the stack, with emscripten's
  default of 64 KB it ends with "memory access out of bounds".
- **grobx** (new in the old repo, 9333): as the Rust packages above
  (`${{ compiler("c") }}`, no `MATURIN_PYTHON_SYSCONFIGDATA_DIR`). Both
  flavors are built without the engine's `threads` feature, as in the old
  repo. **grobx-sage** was `noarch: python`: it needs grobx and passagemath,
  which only exist for wasm, so it is built once per Python with
  `cross-python`, as keyring is; generic-testing runs without the
  `target_platform` override.
- **libogg**, **libvorbis** (new in the old repo): static only, no thread
  code. Built from the release archives (with a checksum) and not from the
  git server, which answered 502 now and then. `sed -i.bak` in the scripts (works on macOS too). `libvorbis-static`
  depends on `libogg-static` with an upper bound. The tests check data:
  packets through ogg pages and back, and a second of sound encoded and
  decoded with `libvorbisfile`.
- **xeus-r**: 0.11.2 to 1.0.0 (old repo 9346), for R 4.6 only (1.0.0 needs
  it; the 0.11.2 builds for R 4.5 stay on the channel). `hera` is no longer
  built from the kernel's source: it is the run dependency `r-hera` (noarch,
  conda-forge), so the build requirements it needed are gone
  (`cross-r-base`, `r-evaluate`, `r-glue`, `r-IRdisplay`, `r-repr`); new in
  host `r-cpp11`, pins on `xeus` and `xeus-lite-static`. Not taken, as
  before: the `static_libpython` variant with its build string prefix and
  patch `0001-Set-python-libs-from-env` (`-DXEUS_R_LINK_LIBPYTHON=OFF`
  stays). Kept: the worker pool and the worker start of the threaded flavor.
- **skia-pathops** (new in the old repo, 9348): `python` in host (added by
  `port add`), nothing else.
- **libvpx** (new in the old repo): with threads in the threads flavor
  (`--enable-multithread`; the old repo turned them off everywhere). The
  caller asks for them (`g_threads`, `threads`; default: none), and libvpx
  itself returns an error when one cannot start. The test encodes and
  decodes with VP8 and VP9 and compares the pictures; with threads also that
  they are started, that VP9 gives the same bytes as without, and that an
  empty pool is an error, not a hang.
- **openexr** (`openexr-static`) 3.4.18 -> 3.4.19 from the old repo (9357,
  `emforge port update`): version and checksum only. Threading stays off
  (`OPENEXR_ENABLE_THREADING=OFF`) in both flavors. Nothing depends on it.
  3.5.5 (version update, 2026-12-26): the three patches are redone against
  3.5.5 with the same effect. `disable-openjph` is now one line (the branch
  with the vendored OpenJPH is `elseif (NOT EMSCRIPTEN)`), `disable-htj2k`
  also covers the new `EXR_COMPRESSION_LJ2K` case (it shares the HT code),
  `disable-sse-wasm` follows the changed condition. New in 3.5 and built:
  the vendored zstd (`EXR_COMPRESSION_ZSTD`).
  Build 1: `zstd-static` instead of the vendored zstd (as the old repo).
  `OPENEXR_ENABLE_THREADING` follows the flavor. New test: files with zip,
  piz and zstd compression, with threads also through openexr's thread pool.
- **huggingface_hub** 2.8.0 (version update, 2026-12-26): the patch
  `0001-ask-hub-for-xet-file-info.patch` is gone, 2.8.0 has it (the `Accept`
  header for Xet file info in `get_hf_file_metadata`).
- **x264** (new in the old repo): with threads in the threads flavor (the old
  repo had `--disable-thread` and called the system Linux). Patches: `0001`
  emscripten as a system of its own in `configure`; `0002` when a thread
  cannot start, `x264_encoder_open` ends those that did and returns NULL (they
  were left running, a full pool stayed full); `0003` the number of
  processors from `sysconf`; `0004` the function of the lookahead threads
  gets the type it is called with ("function signature mismatch"). With the 2 cores of a kernel x264 takes 4
  threads by default (3 frames and the lookahead), which is the pool.
  `config.sub` from `gnuconfig`. The test encodes 12 frames without
  threads, with slice threads (same pictures as 2 slices without threads),
  with frame threads, and with a pool that runs empty.
- **iminuit** 2.34.0 (version update, 2026-12-26): the patch
  `fix-hessian-shape.patch` is gone. 2.34.0 compares the two sides of the
  Hessian as `py::ssize_t` (`flatten_hessian` in `src/fcn.cpp`), which is
  what the patch was for (a signed with an unsigned size).
  `overwriteProp.cmake` sets the cmake policy CMP0190 to OLD: 2.34.0 asks
  for the policies up to cmake 4.4, and with CMP0190 (cmake 4.1) FindPython
  runs the interpreter it is given through `CMAKE_CROSSCOMPILING_EMULATOR`,
  which is node here ("Could NOT find Python (missing: Interpreter)"). Other
  cmake packages that find Python will need the same once they ask for
  policies of cmake >= 4.1.
- **mapbox-earcut** (new in the old repo): built as soxr-python is
  (`${PYTHON}`, FindPython pointed at the target Python); no upper limit on
  nanobind. No thread code. New tests: a circle with a hole (area and number
  of triangles), all four number types, the first import in a thread.
- **rtree** (new in the old repo): the `sed` on `rtree/finder.py` is the patch
  `find-library-in-prefix.patch` now. One package for both flavors (nothing
  is compiled, it loads `libspatialindex_c.so` with ctypes), tested with
  each. New tests: an index from a generator (a callback from C++ for each
  item), an index in a file, the first import in a thread, three threads
  with an index each.
- **libffi** (`libffi-static`) 3.8.3 (version update, 2026-12-26): patch
  `0001` made again and renamed
  (`0001-wasm-EM_JS-functions-work-in-a-side-module.patch`). 3.8.3 has a
  second JS helper that EM_JS functions call by name (`vararg_slot_info`):
  a macro now, like `unbox_small_structs`. New in 3.8.3: closures are wasm
  trampolines, and their JS (four functions and a cache) stands after the
  body of the EM_JS function `ffi_prep_closure_loc_js`. The dynamic linker
  evaluates an EM_JS function of a side module as `(args) => BODY`, so that
  cannot be loaded; the functions are inside the body now and the cache of
  compiled trampoline modules is a property of the function table. New test
  `link_test/`: a call with structs, a variadic call and two closures, in
  node, linked statically and as a side module loaded with `dlopen`.
  Nothing uses the new library before `python` is built again.
  Build 1: `libffi.pc` is in the package (it was deleted, its paths were
  those of a staging folder). Installed into the prefix directly, so conda's
  prefix replacement does what the old repo does with `sed`. The link test
  uses it.
  **cffi** (build 1) finds libffi with it and links it. Before, its library
  was the literal text `$PREFIX/lib/libffi.a`; the package imports `ffi_call`
  and used the older libffi inside `libpythonX.Y.so`. That one passes a wrong
  `int` in some variadic calls; with 3.8.3 the test for it passes, so its
  `xfail` is gone. `-mno-extended-const` as for `libpythonX.Y.so`.
- **primecount** build 1: the threads flavor uses primecount's threads now.
  `ThreadPool.cpp` of the recipe, which does everything in the calling
  thread, replaced the thread pool in both flavors; it is only for the
  flavor without threads now. Patch `0001`: when a thread cannot start, the
  others do its work (it ended the program). New test: the same counts with
  one thread, with two, and with a pool that is empty.
- **primecountpy** (new in the old repo): `primecount-static` with threads:
  one per core, the calling one included, so one is taken from the pool of a
  kernel and kept. The test checks this, `prime_pi_128` with numbers above
  32 bit, and a call in a Python thread. The first import has to be in the
  main thread, on every platform: cysignals sets a signal handler.
- **logbook** 1.10.1 (version update, 2026-12-26): since 1.9 the compiled
  module `logbook._speedups` is Rust (pyo3), not Cython. Build requirements
  `setuptools-rust`, `rust-nightly` and `cargo-bundle-licenses` instead of
  `cython` (as bcrypt and tiktoken); the licenses of the Rust crates are in
  the package (`THIRDPARTY.yml`); `typing_extensions` in run. Patch `0001`
  is gone with the Cython file it changed. The test uses the new signature
  of `group_reflected_property`.

- **python-xxhash** (new): tests for threads: first import in a thread, and one
  hash object updated from three threads (it gives the GIL back while it
  hashes).
- **m4** 1.4.21 (version update, 2026-12-26): the patches
  `obstack_alloc_fail.patch` and `sys-random-stddef.patch` are gone: the
  first no longer applies (obstack was rewritten in gnulib) and 1.4.21 builds
  without it; `sys_random.in.h` now includes `<stddef.h>` wherever the C
  library is not glibc, which is what the second did. New patch
  `0001-gnulib-locale-name-on-emscripten.patch`: gnulib's
  `getlocalename_l-unsafe.c` stops with "Please port gnulib ... to your
  platform!"; emscripten takes the musl way now (`nl_langinfo_l`), which was
  only chosen with `__linux__`. Should go to gnulib.
- **passagemath-brial**, **passagemath-libecm** (new in the old repo): as
  passagemath-homfly and passagemath-m4ri-m4rie (`--ignore-requires-python`
  for Python 3.15, the bot's group `passagemath`). No run dependency or
  constraint on the static libraries, they are linked into the modules.
  brial also needs `-include ctime` and `-Wl,--allow-multiple-definition`
  (libz twice). It was only imported in the test; now it computes with
  Boolean polynomials and a Groebner basis. No thread code in either;
  `groebner_basis_first_finished` of brial starts processes, which do not
  exist here. The new tests showed errors in both libraries:
- **libbrial** build 2: wrong results in a Python module (`y+z` after `y*z`
  gave `y*z`). brial's cache uses the address of an empty function as the key
  of an operation; in a side module functions with the same content get one
  address (a program is not affected). Patch 0001 gives each its own content.
  Compiled with `-O2` now; it was built without optimization.
- **ecm** build 2: `libecm.a` had the file `libgmp.a` as a member
  (`--with-gmp`), so no side module could link it. With threads, the
  temporary number of `schoen_strass.c` is one per thread again
  (`THREAD_SAFE_GT=0` was set in both flavors).
- **opencv** 5.1.0 (version update, 2026-12-26): `libopencv` now has
  `lib/liblibharfbuzz.a`. Since 5.1 `putText` and `getTextSize` draw with
  HarfBuzz (hb-raster) and opencv builds its own small subset of it (14.2.1,
  `HB_TINY`) when no system one with that API is found; the exported cmake
  targets name the library, so the test of `libopencv` failed without it.
  `harfbuzz-static` of the channel is not used: it is built with
  `-Draster=disabled`. `WITH_HARFBUZZ=OFF` was not an option, both functions
  would only raise an error. A program that links `libopencv` and
  `harfbuzz-static` has the `hb_*` symbols twice (not tried). Both tests draw
  a text now. Threading is as before: no parallel framework in either flavor.
  Build 2 (tests only): `test_pyopencv.py` run as `pytester --pool 4 8/4`
  also asserts the first import of `cv2` and a blur and resize in a Python
  thread, that `setNumThreads(64)` changes nothing (`getNumThreads()` stays
  1) and that no thread is taken.
## Known, not fixed yet

- **cross-r-base** (build 5): R packages compile Fortran through
  `bin/flang-weak-common` (`FC` in the `Makeconf` the activation writes).
  flang makes a common symbol of every COMMON block without initial values,
  and LLVM cannot write those into a wasm object ("common symbols are not
  yet implemented for Wasm"): r-mvtnorm and r-mclust did not compile. The
  wrapper compiles the file to LLVM IR, turns `common` into `weak` there
  (the linker still merges the definitions of all files, and the one of a
  BLOCK DATA, which is a normal definition, wins) and compiles the IR. The
  old repo used a package `llvm-toolchain_<platform>` (another flang and
  linker) for these recipes; it has no recipe there and is not on our
  channel. The right place is flang itself (one line in
  `flang/lib/Lower/ConvertVariable.cpp`, `declareCommonBlock`: weak instead
  of common linkage for wasm), with the next rebuild of
  `flang_emscripten-wasm`; then the wrapper can go. Fortran outside of R
  (arpack, octave: not ported) still has the problem until then.
- **r-mvtnorm**, **r-mclust**: `compiler('fortran')` instead of
  `llvm-toolchain_<platform>`, no `build.sh` (it only set that toolchain
  up). Tests check results of the Fortran code (`pmvnorm`, `pmvt`; `Mclust`
  finds three groups).
- **r-copula** (ported), **r-pcapp**: a test with a checked result each
  (`pCopula` of a normal copula goes through mvtnorm's Fortran).
- **libgdal-core** (second try): also `-include atomic`
  (`apps/gdalalg_raster_tile.h` uses `std::atomic` without the header).
- **awkward-cpp** (second try): `libawkward.so` is also copied to
  `$PREFIX/lib`: `_ext.so` needs it and the loader looks for needed
  libraries there, not next to the module (404 for `libawkward.so`).
- **arrow** (second try): `boost-cmake/BoostConfig.cmake`, a stand-in passed
  as `Boost_DIR`: cmake 4 has no FindBoost module and `libboost-headers`
  ships no cmake files.
- **arrow** (build 1, only the test of `pyarrow` changed): the test says
  that pyarrow is serial in both flavors and takes no thread of the pool:
  group by, sort, Parquet and CSV reading with `use_threads=True`, also
  with `set_cpu_count(64)` and `set_io_thread_count(64)`, on the main
  thread and in a Python thread. The thread counts pyarrow reports (8) are
  what Arrow without threads uses as its number of tasks at a time, not
  threads.
- **iceberg-cpp**: `ninja all libzstd_static`: the zstd it fetches is
  excluded from `all` and nothing links it in a static build, but `install`
  wants `libiceberg_vendored_zstd.a`. (Our `zstd-static` is not found
  instead: it has no `zstdConfigVersion.cmake`, and iceberg asks for a
  version.)
- **pytensor-base**: `python` in build (cross-python: "Version mismatch:
  host=3.14, build=3.15") and in run; not built for Python 3.15 (pytensor
  3.3 asks for `<3.15`).
  3.4.1 (version update, 2026-12-26): the patch
  `0004-use-target-sized-numba-indices` is gone, 3.4.1 has it
  (`vectorize_codegen.py` uses `types.intp`). Built for Python 3.15 too
  (3.4 asks for `<3.16`). `etuples`, `logical-unification`, `minikanren`
  and `cons` are no run requirements any more: 3.4.1 does not list or
  import them.
- **nelson**: `-include algorithm` (`ListFiles.cpp` uses `std::sort`
  without the header).
- **scikit-plots**: built without OpenMP: meson found it (emcc takes
  `-fopenmp`), and with it every module imports a shared memory, which the
  no-threads Python cannot load.
- **sparrow**: new patch `0001`: `float16_t.hpp` includes `<exception>` (it
  calls `std::terminate`; the header is installed, so users had the same
  error). The test's cmake call passes `${CMAKE_ARGS}` (wasm64).
- **sparrow-ipc**: new patch `0003`: `any_output_stream.hpp` includes
  `<ios>` (`std::streamsize`; installed header as well).
  `flatbuffers 25.9.23.*` in build, the version of our `flatbuffers-static`
  (`flatc` from conda-forge is 26, and the generated headers refuse another
  version).
- **pygame-ce**: emscripten 7 names the SDL2_image port `...-legacysjlj`
  (was `...-wasm-sjlj`), and the ports of the threads flavor `...-mt...`;
  the names in pygame's `meson.build` are changed to the ones that were
  built. The SDL ports are built through emcc (it builds the variant that
  goes with the compiler flags), the ports they need before, by embuilder.
- **icu**: `config/mh-linux` is copied to `config/mh-unknown` before the
  cross build: ICU's configure does not know the host
  `wasm32/wasm64-unknown-emscripten`, and the `mh-unknown` it then takes
  stops make ("configure could not detect your platform").
- **pycdfpp** 0.21.0 (version update, 2026-12-26): the recipe had no run
  requirements; `python`, `numpy` (imported by `pycdfpp/__init__.py`; the
  test had added it by hand) and `pyyaml` are listed now, as upstream's
  metadata does. The test also writes a CDF with a variable and attributes
  to memory and reads it back (it only created an empty `CDF()`).
- **scip**: `libboost-headers`.
- **astropy**: the `astropy` metapackage was `noarch: python`; now built
  once per Python. `python` in host and run of `astropy-base`, `set -e` and
  `${PIP_ARGS}` in its build script.
- **cmr, jxrlib, jasper, libgit2, git2cpp, proxsuite** (wasm64 only): on
  wasm64 `CMAKE_ARGS` has `-DCMAKE_C_FLAGS=-m64`. A cmake call with
  `${CMAKE_ARGS}` therefore no longer reads `CFLAGS` there (cmr: `gmp.h` not
  found; jxrlib: `-Wno-error=incompatible-pointer-types` lost), and a later
  `-DCMAKE_C_FLAGS=...` of the recipe removes the `-m64` that tells cmake
  the pointer size (libgit2: `libgit2ConfigVersion.cmake` checked for 4-byte
  pointers). These recipes pass `-DCMAKE_C_FLAGS="${CFLAGS} ..."` after
  `${CMAKE_ARGS}` (`CFLAGS` has `-m64` on wasm64). jasper, proxsuite
  (tests) and git2cpp: the cmake call passes `${CMAKE_ARGS}`.
- **jasper** 4.3.0: no CPS file (`JAS_ENABLE_CMAKE_PACKAGE_CONFIG_CPS=OFF`,
  as in the old repo). cmake prefers it to the cmake config, and it asks for
  a config file of `JPEG`, which our jpeg package does not have.
- **cdshealpix, mocpy**: as the Rust packages above (C compiler,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR`).
- **tarski**: `-include iterator` (`onecell/opennucad.cpp` uses
  `std::inserter` without the header).
- **symengine** 0.16.1 together with **python-symengine** 0.16.0 (version
  update, 2026-12-26): symengine.py 0.16.0 asks cmake for SymEngine 0.16.0
  or newer ("Could not find a configuration file for package SymEngine that
  is compatible with requested version 0.16.0", found 0.15.0), so the
  library is updated in the same pull request; python-symengine's pins are
  `symengine-dev` / `symengine` `>=0.16.0,<0.17`.
  Build 1: the two xeus-cpp patches of the old repo (9400).
  `WITH_SYMENGINE_THREAD_SAFE` (atomic reference counts) follows the flavor;
  python-symengine is rebuilt, since the counting is inline in the headers.
  The kernel test reports through stderr instead of `assert`, and uses one
  expression from two threads in the threads flavor.
- **libaom**: `-DENABLE_APPS=OFF`: 3.15 builds `aomdec` / `aomenc` under
  that option, no longer under `ENABLE_EXAMPLES`, and they do not link as
  side modules (duplicate symbols). The cmake calls pass `${CMAKE_ARGS}`.
- **xleaflet**: built against `xwidgets` 1.0 (asked for `>=0.31.1,<0.32`,
  which the channel does not have): new patch `xwidgets-1.patch` sets the
  version cmake asks for. Upstream 0.22.1 has no release for xwidgets 1.0;
  it compiles unchanged, nothing runs it (the test only checks the files).
- **rasterio**: `python` in host and run, C++ compiler.
- **docling-parse** (new): source from PyPI instead of a git tag (same files);
  `docling-core >=2.109` as upstream says; `tabulate` dropped from run (only
  a development dependency). `threads.patch`: the default number of threads
  is one per core (was 4), and when fewer threads can be started than asked
  for, those that did start decode all pages; without any `has_tasks` raises
  and can be called again. Tests: pages decoded and rendered in parallel.
- **pyogrio, casa-formats-io**: `${PIP_ARGS}` (pip looked at PyPI).
- **xgboost**: `-include exception` (`xgboost/span.h` calls
  `std::terminate` without the header). 3.0.2 -> 3.0.3 from the old repo
  (9354, `emforge port update`): version and checksum only; still serial
  (`use_openmp=false`, `DMLC_ENABLE_STD_THREAD=0`) in both flavors. The
  metapackage `xgboost` pins `py-xgboost` exactly and is an output of the
  same recipe; nothing else depends on it.
  Build 1 (tests only): `test_xgboost.py` run as `pytester --pool 4 8/4`
  also asserts the first import and a training in a Python thread, that
  `build_info()` says no OpenMP, and that a training takes no thread and
  gives the same result with `nthread` unset, 1 and 64.
  3.5.0: uses threads in the threads flavor, through the thread pool that
  upstream has now as another choice than OpenMP (`USE_THREADPOOL`), and
  `DMLC_ENABLE_STD_THREAD=1`; one worker per reported core, less the caller,
  kept. New patch `0001-threadpool-takes-the-threads-it-gets`: fewer free
  threads (or none) is no error. Upstream builds with scikit-build-core, so
  the packager patch is gone, and so is `-include exception` (fixed
  upstream). Without threads still serial; patch
  `0002-text-parser-one-block-needs-no-thread` makes reading a text file
  work there ("thread constructor failed").
- **tokenizers-cpp**: `python` in build is a tool only (`python >=3.12`),
  so the library is not built once per Python.
- **geogram**: `-include alloca.h -include cstdlib` (nanobind calls
  `alloca`, `malloc`, `free` and `abort` without the headers).
- **scip** (second try): `-include cstdlib -include cerrno` (the bundled
  amplmp headers call `exit` and use `errno` without the headers).
- **executorch-cpp**: `flatbuffers 25.9.23.*` in build: `flatc` from
  conda-forge was 26, our `flatbuffers-static` is 25.9.23 (the generated
  headers refuse another version). The cmake calls pass `${CMAKE_ARGS}`
  (wasm64).
- **tokenizers-cpp** (second, third try): the test's downloads fail loudly
  and retry (an error page saved as the model showed as "Model is not
  initialized"); its cmake call passes `${CMAKE_ARGS}` (wasm64).
- **lpython**: `-include type_traits` (`libasr/containers.h` uses
  `std::is_trivial` without the header); the cmake call passes
  `${CMAKE_ARGS}`.
- **opencv**: `python` in build and host of the staging output
  (cross-python: "Version mismatch: host=3.14, build=3.15").
- **astropy-healpix, photutils, regions, reproject, healpy, pillow-heif**:
  `python` in host, `${PYTHON}` / `${PIP_ARGS}` as shell variables.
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
- **xtensor-blas** (build 1): it could not be linked or run with our
  openblas ("function signature mismatch"). The build script turned the
  `void` return types into `int` (right for the f2c based openblas of the
  6.x channel; ours, built with flang, returns `void`): gone, with it
  `shared.patch`, which upstream has. Patch `0001` declares the hidden string
  lengths of the LAPACK functions that xtensor-blas calls (as default
  arguments, 1). Patch `0002`: the header path of CppInterOp 2, for xeus-cpp.
  Tests: products, solvers, decompositions in node, and in the kernel, with
  threads also from two threads at once.
- **cohomcalg-static** 0.50 (version update, 2026-12-26): the patch
  `0001-run-traverse-worker-inline-without-threads.patch` is gone. Upstream
  changed its threading in 0.42: no thread is started unless `--threads=N`
  is given (default 1), and a thread that cannot be started is not an error
  (it goes on with those it got). Before, it started one worker per core.
  The test also runs with `--threads=2` in the threads flavor.

- **flang_emscripten-wasm** (build 1), the two Fortran problems above fixed
  in the compiler:
  - COMMON blocks: patch `0008`. Where a FIR global becomes an LLVM global
    (`flang/lib/Optimizer/CodeGen/CodeGen.cpp`), common linkage becomes weak
    for wasm targets. That is what `flang-weak-common` does on the LLVM IR,
    and it also covers the other user of common linkage (a `BIND(C)` module
    variable without initial value). Known difference to real common
    symbols: the linker takes one of the definitions, not the largest, so a
    block declared with different sizes in different files is not safe.
  - Threads: the activation adds `-Xflang -target-feature -Xflang +atomics
    -Xflang -target-feature -Xflang +bulk-memory` to `FFLAGS` when
    `EM_FORGE_THREADS` is set. For that the activation script is now named
    `activate_zz-flang_<platform>.sh`, so it runs after
    `activate_z-emscripten-mt.sh` (as rust-nightly does). Only builds that
    use `$FFLAGS` get the flags.
  - Tests: a file with a COMMON block compiles; in an environment with
    `emscripten-mt`, `FFLAGS` has the thread flags and the object has the
    atomics feature.
  - Not changed yet: the `FFLAGS` lines in the `build.sh` of lapack, slicot
    and arpack and `flang-weak-common` (cross-r-base, arpack) are no longer
    needed with this build.

## Known, not fixed yet

The current list is `KNOWN_ISSUES.md`. The notes below are older; some are
outdated (threads can call JavaScript now, wasm64 is built).

- **arpack**: its C interface (`arpack.h`, `dsaupd_c` and the others with
  string arguments) cannot be called: our flang gives a `bind(c)` procedure
  one hidden length argument per `character` argument, which the C header
  does not have (wasm-ld: "function signature mismatch: dsaupd_c", then
  "unreachable" at the call). Call the Fortran routines (`dsaupd_`, with the
  lengths at the end) instead.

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
