# clang

## Upstream

- [ ] **LLVM clang interpreter**: cells of a threaded xeus-cpp are linked
  without shared memory (draft only, not in a recipe).

## Changes

- **clang**: every output lists the compiler in its own build requirements.
  An output of a recipe with a shared build step solves its own host
  environment; without the compiler nothing there says which ABI flavor to
  take, so the threaded `clangdev-static` was pinned (exact) to the
  `llvm-static` without threads and could not be installed. Rule for such
  recipes: an output with flavored packages in host needs the compiler.
- **clang** (build 7), new patch `wasm-interpreter-threads` (only compiled
  in with threads, `__EMSCRIPTEN_SHARED_MEMORY__`; nothing changes without):
  clang's interpreter (`clang/lib/Interpreter/Wasm.cpp`) compiles the module
  of a cell with `+atomics,+bulk-memory` and links it with `--shared-memory`
  and emscripten's start-up code for thread-local storage
  (`/lib/wasm32-emscripten/pic/crtbegin-mt.o` or `wasm64-...` in the file
  system of the program, as in emscripten's sysroot; whoever links the
  interpreter in puts the file there). A threaded program refused the module
  before ("mismatch in shared state of memory"). And the constructors of the
  module (global initializers, top-level statements) are no longer run by
  `dlopen`: they are moved into one function, which the interpreter calls
  after `dlopen` has returned. `dlopen` runs constructors before the other
  threads know the module, so a thread started by a top-level statement
  (`std::thread t(f);`) ran in a worker whose function table did not have
  `f` ("invalid address in funcref table"). A C++ exception that leaves a
  top-level statement now arrives at the caller of the interpreter (xeus-cpp
  reports it), where `dlopen` swallowed it before ("Failed to load
  incremental module").
- **clang** (build 8): `clangdev-static` and `clang-interpreter-static`
  install the license into `share/licenses/<their name>`; `libclang` and
  `libclang-cpp` ship the licenses of the static libraries they are linked
  with (`license_file`).
