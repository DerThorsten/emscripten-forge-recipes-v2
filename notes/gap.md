# gap

## Changes

- **gap** (build 2): the threads flavor is built with `-pthread`. `build.sh`
  unset `EMCC_CFLAGS` (which holds `-pthread` of `emscripten-mt`) and removed
  GAP's own pthread flags, so the threads package had no threaded code
  (generic-testing: "pinned to pthreads_* but no library was compiled with
  -pthread"). Both now only happen in the no-threads flavor.
- **gap** (build 3): GAP's garbage collector (GASMAN) scans the C stack for
  live objects, but wasm keeps locals off it. wasm32 no longer uses Asyncify
  for that: Binaryen's `--spill-pointers` pass writes the pointers to the
  stack, and `emscripten_scan_registers` (only there with Asyncify) is not
  called. wasm64 stays on Asyncify (the pass aborts there in Binaryen 7.0.5,
  "unhandled pointerType"). A program that links `libgap.a` on wasm32
  (passagemath-gap) must link with `-sBINARYEN_EXTRA_PASSES=--spill-pointers`
  too; before, its first collection aborted ("compile your program with async
  support"). New test in the build: `gc_test.g` holds objects only in C
  locals across forced collections and computes in groups (M12, M24, ...).
  GAP on wasm64 needs `-s 512m` (or less) at start, else it aborts (OOM).
- **gap** (build 4): installs its license into `share/licenses/gap-static`, so
  that packages linked with it can ship it. Its pin of zlib is as wide as the
  one in `variant.yaml`.
