# r-base

## Changes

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
- **r-base** (both versions): ships the licenses of the static libraries it
  is linked with (`license_file`). The output does not have the host
  environment of the staging step, so `build.sh` saves the licenses in
  `library-licenses` and the output copies them back (not part of its files).
