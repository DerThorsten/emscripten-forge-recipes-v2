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
