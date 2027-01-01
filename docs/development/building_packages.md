# Building packages

Everything is done with `emforge`, the tooling of emscripten-forge. It is
installed by [`pixi`](https://pixi.prefix.dev/latest/#installation); run it
from the root of the recipes repository. Under the hood it calls
`rattler-build`.

## Build one package

```bash
# for one platform
pixi run emforge build regex --platform emscripten-wasm32
pixi run emforge build regex --platform emscripten-wasm64

# for both platforms
pixi run emforge build regex
```

`regex` is the **name of the package**. A folder works too, and stands for
every recipe in it:

```bash
pixi run emforge build recipes/recipes_wasm/regex
```

Any package of a recipe selects the whole recipe, and the recipe is built in
all its variants: once per Python version, and once with and once without threads
(see {doc}`threads`).

The packages end up in `output/<platform>/`, and each recipe build writes its
log to `output/logs/`.

## What else `build` can do

```bash
# one variant only, for experiments: with threads (without: emscripten), Python 3.14
pixi run emforge build regex --platform emscripten-wasm32 --flavor emscripten-mt --variant python=3.14

# what would be built, without building
pixi run emforge build regex --dry-run

# also everything that needs the package
pixi run emforge build zlib-static --with-dependents

# everything whose recipe changed since a git ref (what CI does)
pixi run emforge build --since origin/main

# go on after a failure with what does not need the failed package
pixi run emforge build numpy scipy --keep-going

# do not build what the channel already has
pixi run emforge build scipy --extra=--skip-existing=all
```

## Other commands

```bash
pixi run emforge list                 # every package the recipes produce
pixi run emforge order                # all packages in build order
pixi run emforge dependents zlib-static   # what has to be rebuilt after zlib-static changed
pixi run emforge lint                 # check the recipes against the repo rules
pixi run emforge verify               # check the built packages in output/
```

Every command has `--help`, `--json` and `--dry-run`. The full reference is in
the [emforge documentation](https://derthorsten.github.io/emscripten-forge-tooling-v2/).

## Calling rattler-build directly

Prefer `emforge`. To see the exact `rattler-build` command of a build, run it
with `--dry-run`:

```bash
pixi run emforge build regex --platform emscripten-wasm32 --dry-run
```
