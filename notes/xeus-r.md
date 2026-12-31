# xeus-r

## Changes

- **xeus-r**: no Python (patch, `r-main-module-abi`, variant prefix removed);
  the same worker pool as R in the threaded flavor. Not built for R 4.6:
  conda-forge has no `r-irdisplay` for it.
- **xeus-r** (threads): the thread workers start from the kernel's own
  source, as in xeus-python. Emscripten starts them from "its own URL",
  which for a kernel is the URL of whatever loaded it.
- **xeus-r** (build 3), with threads. Found in the browser; the recipe test
  runs in node, which starts workers on the fly and cannot see either:
  - the kernel ended its emscripten runtime at the first message of a thread
    worker, and with it all thread workers; every later thread failed with
    "Resource temporarily unavailable". It now keeps its runtime.
  - a pool of 8 workers instead of 4: RcppThread packages use two threads
    per core.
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
- **xeus-r**: 0.11.2 to 1.0.0 (old repo 9346), for R 4.6 only (1.0.0 needs
  it; the 0.11.2 builds for R 4.5 stay on the channel). `hera` is no longer
  built from the kernel's source: it is the run dependency `r-hera` (noarch,
  conda-forge), so the build requirements it needed are gone
  (`cross-r-base`, `r-evaluate`, `r-glue`, `r-IRdisplay`, `r-repr`); new in
  host `r-cpp11`, pins on `xeus` and `xeus-lite-static`. Not taken, as
  before: the `static_libpython` variant with its build string prefix and
  patch `0001-Set-python-libs-from-env` (`-DXEUS_R_LINK_LIBPYTHON=OFF`
  stays). Kept: the worker pool and the worker start of the threaded flavor.
- **xeus-r**: ships the licenses of the static and header-only libraries it is
  built with (`license_file`).
