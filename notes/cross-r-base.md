# cross-r-base

## Changes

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
