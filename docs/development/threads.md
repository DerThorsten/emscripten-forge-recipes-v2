# Threads

Every package with compiled code exists in two flavors: without threads and
with threads (pthreads, shared memory). The two cannot be mixed in one
environment.

## For users

Without asking, an environment gets the flavor **without threads**. To get the
threaded flavor, add this to the requested packages:

```
emscripten-abi=*=pthreads_*
```

A page that loads threaded packages must be cross-origin isolated (the
`Cross-Origin-Opener-Policy` and `Cross-Origin-Embedder-Policy` headers),
because threads need `SharedArrayBuffer`.

### How many threads there are

A program in the browser cannot start a web worker while it is running, so
the threads come from a pool that is made when the runtime starts and never
grows:

- The pool has 4 threads by default. The page that starts the runtime can
  choose another size with the option `pthreadPoolSize`.
- A thread asked for when the pool is empty fails with an error (in Python:
  `RuntimeError: can't start new thread`). Nothing waits and nothing aborts.
- The number of cores a program sees (`os.cpu_count()`,
  `std::thread::hardware_concurrency()`) is half the pool, at most the cores
  of the machine and at least 1: 2 with the default pool. The option
  `numLogicalCores` sets it directly; keep it at or below the pool size.
- Libraries size themselves by that number. Two libraries with 2 threads each
  fill a pool of 4: a page that uses several threaded libraries needs a
  bigger pool.

Both options are options of the runtime (pyjs, and every kernel linked with
our compiler package). A JupyterLite site cannot pass them to a kernel yet.

Known problems of single packages are in
[KNOWN_ISSUES.md](https://github.com/DerThorsten/emscripten-forge-recipes-v2/blob/main/KNOWN_ISSUES.md).

## For recipe authors

There is nothing to do in most recipes. The flavor comes from the compiler:

- `${{ compiler('c') }}` and `${{ compiler('cxx') }}` have two entries in
  `variant.yaml` for emscripten: `emscripten` and `emscripten-mt`. Every
  recipe that uses the compiler is therefore built twice.
- The threaded compiler adds `-pthread` and sets `EM_FORGE_THREADS=1`. A build
  script that has to differ reads that variable:

```bash
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    MAKE_ARGS+=(USE_LOCKING=1)
fi
```

- The compiler packages add the dependency on the `emscripten-abi` package of
  the right flavor (a run export). Never pin `emscripten-abi` by hand.
- In the flavor without threads, the compiler removes `-pthread` from the
  command line. Do not remove it from a project's build files in the recipe.

A recipe that cannot be built with threads opts out:

```yaml
build:
  skip:
  - c_compiler == "emscripten-mt"
```

Say why in a comment next to it.

### A package with threads of its own

- Its default number of threads is the number of cores the runtime reports.
  Do not put a number of your own into a patch.
- It must not end the program when a thread cannot be started: take the
  threads that did start, or raise an error.
- Its test must use the threads, with as few free threads as a kernel has.
  The test runtime has a pool of 16: a test first starts threads that only
  wait until 4 are left (see `recipes/recipes_wasm/numba/test_threads.py`).
