# onnxruntime

## Known issues

- **onnxruntime** is on the channel in all four variants. What a user must know:
  - The threads flavor is onnxruntime's threads build: the env must be
    created with `CreateEnvWithGlobalThreadPools`; with a plain `CreateEnv`,
    `CreateSession` fails ("the env must be created with ...").
  - A program that uses the WebGPU provider must be linked with `-sJSPI=1`
    or `-sASYNCIFY=1`. Only JSPI is tested (headless Chromium, software GPU;
    the test model runs 582 of its nodes on WebGPU, 318 stay on the CPU
    provider). Not tested: ASYNCIFY, a real GPU, WebGPU in a worker.
  - The runtime does not exit when `main` returns after a WebGPU session
    (the device keeps it alive).

## Upstream

- [ ] **onnxruntime-web**: WebGPU Softmax gives slightly wrong numbers for a
  tensor above 128 MiB (`maxStorageBufferBindingSize`). No fix; report it.
- [ ] **onnxruntime**: `mlas/lib/qlutgemm.cpp` uses `std::vector` without
  `<vector>`. **Dawn** (emdawnwebgpu): `webgpu.cpp` uses `std::string`
  without `<string>`; the struct layouts are generated for both pointer sizes
  whatever the target is. Our patch: `onnxruntime/patches/dawn-emscripten-forge.patch`.

## Changes

- **onnxruntime**: installs its license into
  `share/licenses/onnxruntime-cpp-static`, so that packages linked with it
  can ship it.
- **onnxruntime** (`onnxruntime-cpp-static`): new file
  `patches/dawn-emscripten-forge.patch`, a patch for Dawn (onnxruntime
  downloads it for the WebGPU provider while configuring). `build.sh` adds
  it to the last of onnxruntime's own Dawn patches, so it is applied with
  them. Two changes:
  - Dawn generated the WebGPU struct layouts for both pointer sizes
    (`gen_struct_info.py`, once with `--wasm64`), and the wasm32 compiler
    package refuses `-sMEMORY64=2`. Now only the layout for the target is
    generated; the JS library gets it in both slots. The other slot is only
    read when linking for the other pointer size, which this package is not
    for. (On wasm64 both were already 64-bit: `EMCC_CFLAGS` has `-m64`.)
  - `webgpu.cpp` (emdawnwebgpu) uses `std::string` without `<string>`; the
    libc++ of emscripten 7 no longer brings it in through other headers.
  C++ is compiled with `-include vector` (`mlas/lib/qlutgemm.cpp` uses
  `std::vector` without the header). `ninja -k 0`, so a failed build shows
  every error.
  The test fails when the model is missing or the session cannot be created
  (it printed "passed" before), and it runs the model (it stopped before
  `Run()` for models with `past_key_values` inputs, which this one has).
  More changes:
  - The threads flavor is built with
    `onnxruntime_ENABLE_WEBASSEMBLY_THREADS=ON` (it was `OFF` in both
    flavors). The flavor's `-pthread` alone already switched onnxruntime to
    its threads behaviour (sessions use the thread pools of the env, so
    `CreateSession` failed after a plain `CreateEnv`: "the env must be
    created with the CreateEnvWithGlobalThreadPools API"), but MLAS was
    compiled without the pools. The test creates the env with global thread
    pools (4 threads) in that flavor, as onnxruntime's own web build does,
    and checks that the pool's threads run.
  - `onnxruntime-wasmConfig.cmake`: `-sSTACK_SIZE=5MB` in the link options
    of the target (`Run()` overflows emscripten's 64 KB: "memory access out
    of bounds"; onnxruntime's own web build uses 5 MB), and
    `-sDEFAULT_PTHREAD_STACK_SIZE=131072` in the threads flavor (also from
    onnxruntime's web build). The file was in the recipe twice (unused file
    and a heredoc in `build.sh`); `build.sh` now installs the file.
  - The test also runs in headless Chromium with the software GPU
    (`tests/browser_test.py`, playwright; linked with `-sJSPI=1`): the model
    on the CPU provider, then on the WebGPU provider, and the logits must
    agree (largest difference seen: 2e-5). It fails when there is no WebGPU
    adapter or when the WebGPU provider gets no node of the model (read
    from onnxruntime's "Node placements" log). It checks the values (finite,
    not constant), not only the shape.
  - The test no longer downloads `model_fp16.onnx` (never used: the fp32
    model is always there).
