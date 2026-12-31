# octave

## Changes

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
- **octave**: ships the licenses of the static libraries it is linked with
  (`license_file`).
