# flang_emscripten-wasm

## Known issues

- **flang:** a COMMON block declared with different sizes in different files
  is not safe (weak instead of common symbols). `flang-weak-common` and the
  `FFLAGS` lines in lapack, slicot and arpack are no longer needed and still
  there.

## Changes

- **flang_emscripten-wasm** (ported): built with 2 jobs on Linux and up to 6
  on macOS instead of 1 (it took hours).
- **Fortran-only static libraries** (lapack, slicot): in the threads flavor
  nothing in them was compiled for threads, because `-pthread` reaches emcc
  (`EMCC_CFLAGS`) but not flang (generic-testing: "pinned to pthreads_* but
  no library was compiled with -pthread"). `build.sh` adds
  `-Xflang -target-feature -Xflang +atomics` (and `+bulk-memory`) to `FFLAGS`
  when `EM_FORGE_THREADS` is set. Since flang build 1 the activation does
  that itself, so these lines in the `build.sh` of lapack and slicot can go
  (the flags are only doubled until then).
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
