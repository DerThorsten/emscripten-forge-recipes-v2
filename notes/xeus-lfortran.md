# xeus-lfortran

## Changes

- **xeus-lfortran** build 1: patch `0004` (the module of a cell is built for
  shared memory in the threads flavor) is applied again. The file was there,
  but its line in `recipe.yaml` was taken out by a commit of the port
  workflow that wrote an older state of some recipes over newer ones
  (c941028, "run 46", after "run 55"). Build 0 on the channel was built with
  the patch; a rebuild from `main` failed 109 of 112 test cases in the
  threads flavor ("mismatch in shared state of memory").
- **xeus-lfortran** (second try): the cell's module also defines and
  exports `_emscripten_tls_init` ("tlsInitFunc is not a function").
- **xeus-lfortran**: patch `0004`: in the threaded flavor the module
  compiled for each cell is built for shared memory too (`+atomics`,
  `+bulk-memory`, `wasm-ld --shared-memory`); loading it failed with
  "mismatch in shared state of memory" (109 of 112 test cases).
  0.71.0: patch `0002` (float128 on wasm64) is dropped, upstream handles it.
- **xeus-lfortran**: ships the licenses of the static and header-only
  libraries it is built with (`license_file`).
