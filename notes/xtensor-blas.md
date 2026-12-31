# xtensor-blas

## Upstream

- [ ] **xtensor-blas**: `cxxlapack` declares the LAPACK functions without the
  hidden string lengths (`potrf`, `potrs`, `trtrs`, `geev`, `gesdd`, `syevd`,
  `sygvd`, `heevd`): wrong everywhere, fatal on wasm. The kernel header
  includes `clang/Interpreter/CppInterOp.h`, which CppInterOp 2 has moved.
  Our patches: `xtensor-blas/patches` 0001, 0002.

## Changes

- **xtensor-blas** (build 1): it could not be linked or run with our
  openblas ("function signature mismatch"). The build script turned the
  `void` return types into `int` (right for the f2c based openblas of the
  6.x channel; ours, built with flang, returns `void`): gone, with it
  `shared.patch`, which upstream has. Patch `0001` declares the hidden string
  lengths of the LAPACK functions that xtensor-blas calls (as default
  arguments, 1). Patch `0002`: the header path of CppInterOp 2, for xeus-cpp.
  Tests: products, solvers, decompositions in node, and in the kernel, with
  threads also from two threads at once.
- **xtensor-blas**: installs its license into `share/licenses/xtensor-blas`,
  so that packages built with it can ship it.
