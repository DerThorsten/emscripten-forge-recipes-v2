# r-base

## Known issues

- R as a program (`bin/R`, `bin/Rscript`) needs `node` in `PATH`; it is for
  the build machine, not for a browser.
- `download.file()` has no libcurl; under node `method = "curl"` works (the
  curl of the machine, through `system()`).
- A pipe is a temporary file: the command of `pipe(cmd, "r")` has finished
  before the first line is read, the one of `pipe(cmd, "w")` starts at
  `close()`. Timeouts of `system()` are not supported (they fork).
- `R CMD INSTALL` needs `--no-multiarch` (`R_ARGS` of cross-r-base): R takes
  `bin/exec/R.wasm` for a second architecture.

## Changes

- **r-base** 4.6.2 build 7, 4.5.3 build 12: R is a program of the build
  machine under node, so that R packages are installed by this R and no
  native R is needed (see `notes/cross-r-base.md`).
  - `bin/R` starts `node bin/Rnode.js` (patch `Run-as-a-program-under-node`,
    `R.sh.in`; not while r-base itself is built, where the script starts
    the native helper R). `Rnode.js` mounts every folder of the machine's
    root at the same path (NODEFS, now linked in: `-lnodefs.js`), gives R
    the environment, arguments and working directory of the process, reads
    a stdin that is not a terminal as a plain file (else R thinks it is
    interactive and `echo ... | R` exits with 0 after an error), writes
    stdout itself (emscripten drops an unfinished last line:
    `Rscript -e 'cat(x)'` printed nothing) and adds "." and ".." to folder
    listings (NODEFS has none; R then skips `inst/`).
  - `system()` starts programs with R's environment and working directory
    (`host-programs.js`, a JS library linked into R; emscripten's own uses
    those of the node process, which `Sys.setenv()` and `setwd()` do not
    change). `system(intern = TRUE)`, `system2(stdout = TRUE)` and `pipe()`
    work through a temporary file (the same patch, `sys-unix.c`:
    `R_em_popen`, `R_em_pclose`). `Sys.which()` works.
  - All of this only when R was started by `Rnode.js` (it sets
    `Module.hostPrograms` and `R_WASM_HOST_PROGRAMS`). In a browser, in
    r-wasm-tester and in a kernel nothing changes: no mounts, pipes are
    "not implemented" as before, `Sys.which()` finds nothing.
  - `bin/Rscript` is a shell script that calls `bin/R`. R's own is a C
    program that starts R with exec, which wasm cannot; `Rscript.wasm` is
    gone (and with it its exception from the prefix replacement).
  - Test `test-node.R`: arguments, real files, exit status, environment,
    working directory, pipes, R starting R.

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
