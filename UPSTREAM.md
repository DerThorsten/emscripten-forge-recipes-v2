# To do upstream

Bugs and limits found while building the emscripten 7 channel that should be
fixed upstream. Tick an entry when it is merged there; add the link when it is
reported.

- [ ] **jupyterlite/xeus**: on a cross-origin isolated page the kernel can read
  a half written answer of a drive request and dies ("Fatal Python error:
  PyGILState_Release"). Reported: draft pull request jupyterlite/xeus#396.
  Until then our sites build from `DerThorsten/jupyterlite-xeus-loader`,
  branch `pr393-coincident-test`.
- [ ] **jupyterlite** (`@jupyterlite/services`): `DriveFS` should turn any
  failure of a drive request into `EIO`, not let a JavaScript exception
  through the file system call. Draft: branch `drivefs-errors-as-errno` in the
  jupyterlite fork (not type-checked).
- [ ] **emscripten**: threads with dynamic linking (a needed library is shared
  by all threads, a thread can load one, table slots, workers of joined and
  detached threads). Our patches: `emscripten-core/patches` 0007, 0009 to 0015.
- [ ] **emscripten**: `pthread_create` leaks the block of the new thread
  (struct, TLS, stack) when `__pthread_create_js` fails, e.g. with `EAGAIN`
  and `-sPTHREAD_POOL_SIZE_STRICT=2`
  (`system/lib/pthread/pthread_create.c`, still so on `main`, 2026-12-27).
  A fix on its own, with a test that runs in node. Our patch:
  `emscripten-core/patches` 0021.
- [ ] **emscripten**: a call that is run from the system queue cannot wait
  for a thread that needs the same thread (recursion guard in
  `emscripten_proxy_execute_queue`). Only matters together with our
  synchronous `_emscripten_dlsync_threads` (patch 0009): goes upstream with
  it, if at all. Our patch: `emscripten-core/patches` 0022.
- [ ] **zlib** (1.4): `find_package(ZLIB CONFIG)` without components fails
  when only the shared or only the static library is installed. Our patch:
  `zlib/patches/0001`.
- [ ] **rust-lang/libc**: wrong types and structs on
  `wasm64-unknown-emscripten` (`nlink_t`, `blksize_t`, `clock_t`,
  `suseconds_t`, `stat`, `timeval`, `msghdr`, `statvfs`, `sem_t`, pthread
  alignment). Our patch: `rust-nightly/patches/0001`.
- [ ] **rust** (`-Zbuild-std`): takes `libc` from crates.io, not from the
  vendor folder of `rust-src`.
- [ ] **maturin**: support for `wasm64-unknown-emscripten`.
- [ ] **maturin** (since 1.17.0, PyO3/maturin#3384): in a cross build with
  `PYO3_CROSS_LIB_DIR`, the interpreter given with `-i` is checked against
  the host (`find_host_python` in `src/python_interpreter/resolver.rs`). A
  crossenv python (what pip runs in, so what the PEP 517 backend passes)
  reports the target and is refused. Our patch: `maturin/patches/0002`.
- [ ] **CPython**: the emscripten trampoline in threads (`python/patches`
  0017, 0019).
- [ ] **xeus-python**: release the GIL when back in the event loop (wasm).
- [ ] **pytorch**: inductor modules for a Python with threads.
  `c10::ThreadPool` ends the program when a thread cannot be started in its
  constructor (the started ones are not joined); inductor writes OpenMP
  loops although `cpp_builder` passes no `-fopenmp` on emscripten; inductor
  should compile in the calling thread on emscripten (`compile_threads`).
- [ ] **pthreadpool**: threads on emscripten in the CMake build (always the
  single-threaded `shim.c`); a failed `pthread_create` is ignored, the pool
  then waits forever. Our patch: `xnnpack/patches/0001`.
- [ ] **numba**: parallel threading layer on emscripten with threads.
  `workqueue.c` ignores a failed `pthread_create` (the first parallel call
  then waits forever). `ir_utils.mk_range_block` / `mk_loop_header` use the
  64 bit range types for intp (breaks any 32 bit platform with parfors);
  `call_parallel_gufunc` only widens the range bounds (int64 bounds on a 32
  bit platform). `static_getitem` of a tuple ignores another integer type
  given in `locals` (any platform, serial code). Our patches:
  `numba/patches` 0011 to 0015.
- [ ] **MPSolve**: a thread that cannot be started is ignored (the pool then
  waits forever); the parser calls the lexer with a wrong signature. Our
  patches: `mpsolve/patches` 0001, 0002.
- [ ] **gfanlib**: `Matrix * Matrix` does not compile; a thread that cannot be
  started ends the program; bare `ar` in the Makefile. Our patches:
  `gfanlib/patches` 0001 to 0003.
- [ ] **Macaulay2**: aborts if a thread cannot be started (supervisor, and
  `cytools/computeGV.cpp` with an exception). Our patch: `macaulay2/patches`
  0002.
- [ ] **CoCoA**: configure cannot be told what static external libraries need;
  looks for `libboost_system`, which Boost no longer has. Our patch:
  `cocoa5/patches` 0001.
- [ ] **cysignals**: `sig_on` without the trampoline on emscripten.
- [ ] **xgboost** (3.5.0): `ThreadPool` ends the program when a later thread
  of a new pool cannot be started (the started ones are not joined), and
  needs all threads it asks for. **dmlc-core**: `TextParserBase::FillData`
  starts a thread for a single block. Our patches: `xgboost` 0001, 0002.
- [ ] **primecount**: ends the program when a thread of its pool cannot start.
  Our patch: `primecount/patches/0001`.
- [ ] **tabicl**: make `psutil` optional; two fixes for the ONNX export.
- [ ] **BRiAl**: the cache key of an operation is the address of a function
  that only returns NULL; where equal functions are merged, operations share
  their cached results. Our patch: `libbrial/patches/0001`.
- [ ] **huggingface_hub**: ask the hub for the file info of xet files.
- [ ] **logbook**, **tinyarray**: object layout on wasm.
- [ ] **symengine**: in xeus-cpp an expression in the same cell as the include
  fails ("undefined symbol '_ZN9SymEngine3oneE'"): the header loads the
  library while the cell runs, but its inline functions need data of it. And
  the include of CppInterOp uses the deprecated path. Our patches (from the
  old repo): `symengine/patches/wasm-expression.patch`, `cppinterop-2.patch`.
- [ ] **uuid-utils**: `mac_address` dependency on wasm64.
- [ ] **LLVM clang interpreter**: cells of a threaded xeus-cpp are linked
  without shared memory (draft only, not in a recipe).
- [ ] **LLVM MLIR**: the wasm execution engine with threads (patch 0018).
- [ ] **x264**: when a thread cannot start, `x264_encoder_open` returns NULL
  but leaves the threads that did start waiting for ever. Our patch:
  `x264/patches/0002`. `slicetype_slice_cost` returns nothing but is called
  as a function that returns a pointer: `0004`. Emscripten in `configure` and the number of its
  processors: `0001`, `0003`.
- [ ] **xeus-ocaml**: the OCaml dependencies are not pinned. Its recipe runs
  `dune pkg lock` in the build (no `dune.lock` in the repository), so the
  versions are those of the day, and dune downloads each archive from the
  host of its author with no mirror (`gitlab.inria.fr` for menhir no longer
  serves scripts, 2026-12-26). Our `build.sh` takes those archives from the
  opam cache.
- [ ] **xtensor-blas**: `cxxlapack` declares the LAPACK functions without the
  hidden string lengths (`potrf`, `potrs`, `trtrs`, `geev`, `gesdd`, `syevd`,
  `sygvd`, `heevd`): wrong everywhere, fatal on wasm. The kernel header
  includes `clang/Interpreter/CppInterOp.h`, which CppInterOp 2 has moved.
  Our patches: `xtensor-blas/patches` 0001, 0002.
- [ ] **onnxruntime-web**: WebGPU Softmax gives slightly wrong numbers for a
  tensor above 128 MiB (`maxStorageBufferBindingSize`). No fix; report it.
- [ ] **onnxruntime**: `mlas/lib/qlutgemm.cpp` uses `std::vector` without
  `<vector>`. **Dawn** (emdawnwebgpu): `webgpu.cpp` uses `std::string`
  without `<string>`; the struct layouts are generated for both pointer sizes
  whatever the target is. Our patch: `onnxruntime/patches/dawn-emscripten-forge.patch`.
