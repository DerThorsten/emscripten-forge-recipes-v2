# mlir-python-bindings

## Upstream

- [ ] **LLVM MLIR**: the wasm execution engine with threads (patch 0018).

## Changes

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
- **mlir-python-bindings**: `mlir-static` installs its license into
  `share/licenses/mlir-static`, so that packages linked with it can ship it.
  `mlir` and `mlir-python-bindings` ship the licenses of LLVM and LLD
  (`license_file`); the staging script saves them in `library-licenses`,
  because the outputs do not have the staging host.
