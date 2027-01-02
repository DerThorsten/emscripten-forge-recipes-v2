# iree

## Changes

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
- **iree** (build 3): ships the licenses of the static libraries it is linked
  with (`license_file`); the staging build keeps them in the work folder for
  the outputs.
- **iree** (build 5): source revision `573b7671`, as the old repo's build 1:
  completions go back to the device that waits for them, so one process can
  use a CPU and a WebGPU device. The recipe's tests do not cover this (no
  WebGPU device there).
- Built by CI: 70 to 90 minutes per job.
