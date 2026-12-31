# llvmlite

## Changes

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
- **llvmlite** (build 3): the linker inputs of `WasmExecutionEngine` are
  shipped as `clang_rt.builtins.wasmlib` and `crtbegin-mt.wasmobj` (were
  `libclang_rt.builtins.a`, `crtbegin-mt.o`). The notebook.link build
  dropped the `.a`, so numba failed at its first compile (`wasm-ld: cannot
  open .../libclang_rt.builtins.a`). wasm-ld reads them by content.
- **llvmlite**: ships the licenses of the static libraries it is linked with
  (`license_file`).
