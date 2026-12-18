# Troubleshooting

Building for `emscripten-wasm32` and `emscripten-wasm64` is a complex task. This section collects tips for common issues.

## Build-time errors

### `emscripten-abi ==7.0.5 pthreads_*, for which no candidates were found`

The build needs a package without threads, but only finds its threaded build (or the other way round). The two flavors cannot be mixed (see {doc}`threads`).

This happens when `output/` holds a package in one flavor only: the output folder is the first channel of a build and hides the same package on the emscripten-forge channel. `emforge build` copies the missing builds from the channel before it builds a recipe; if you called `rattler-build` yourself, build the package in both flavors first.

### `hash mismatch` for a package in `output/`

A package file of the same name from an earlier build is still in `output/`, next to an index that describes the new one. Delete the files of that package from `output/<platform>/` and the `repodata*` files in that folder, then build again.

### A package in `output/broken/`

rattler-build moves a package there when its tests fail. It is never uploaded.

## Runtime errors

### `PyLong_FromLongLong`: imported function does not match the expected type

When importing a shared library or Python package at runtime, the following error may appear:

```
LinkError: WebAssembly.instantiate():
   function="PyLong_FromLongLong":
   imported function does not match the expected type
```

or another message mentioning `*LongLong`.

`-sWASM_BIGINT` is normally provided by the toolchain and `cross-python`. If this error still appears:

- Confirm packages come from the same channel generation (do not mix `emscripten-forge/4x`, `6x` and `7x-experimental`).
- Confirm the extension was built against the same Python version that loads it.
- Check that custom `LDFLAGS` / build scripts are not stripping `-sWASM_BIGINT` from the link line.
