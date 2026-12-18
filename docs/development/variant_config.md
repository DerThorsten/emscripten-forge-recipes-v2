# Variant configuration

Similar to conda-forge, emscripten-forge keeps a global pin / variant file: `variant.yaml` in the root of the recipes repository.
`emforge` passes it to `rattler-build`; it follows the [rattler-build variant configuration](https://rattler-build.prefix.dev/latest/variants/) format.

The file serves three purposes:

1. Globally pin package versions used across recipes.
2. List the variants a recipe is built in (Python versions, with and without threads).
3. Select compilers and the emscripten ABI.

## Global pins

Package pins are specified as:

```yaml
# ...
openblas:
- 0.3.*
zlib-static:
- 1.3
zstd-static:
- 1.6
# ...
```

When a recipe depends on a package without a version constraint, rattler-build applies the pin from `variant.yaml`.

Therefore, recipes should omit the version constraint and rely on the global pin instead of writing

```yaml
requirements:
  host:
  - zlib-static 1.3
```

Prefer:

```yaml
requirements:
  host:
  - zlib-static
```

A pin is added when the recipe that needs it is added, not before.

conda-forge's pinning lives in [`conda-forge-pinning`](https://github.com/conda-forge/conda-forge-pinning-feedstock/blob/main/recipe/conda_build_config.yaml). Emscripten-forge maintains its own `variant.yaml` to include emscripten-specific toolchain entries.

## Variants

When a key lists more than one value, rattler-build builds one package variant for each entry. Python packages are built once per Python version:

```yaml
python:
- 3.14.* *_cp314
- 3.15.* *_cp315
```

A recipe with `python` in its requirements then expands into one build per entry. It does not name a version itself:

```yaml
requirements:
  host:
  - python
  run:
  - python
```

The compilers have two entries for emscripten, so every recipe that uses a compiler is also built with and without threads (see {doc}`threads`):

```yaml
c_compiler:
- if: emscripten
  then:
  - emscripten
  - emscripten-mt
```

A Python package with compiled code therefore has four builds per platform.

## Compilers and the emscripten ABI

`variant.yaml` sets the emscripten and flang compiler versions used by recipes:

```yaml
c_compiler_version:
- if: emscripten
  then:
  - 7.0.5

fortran_compiler_version:
- if: emscripten
  then:
  - 23.1
```

It also names the emscripten ABI, the emscripten release that introduced it:

```yaml
emscripten_abi:
- 7.0.5
```

Packages with compiled code depend on the `emscripten-abi` package of that version. The compiler packages add that dependency; a recipe never pins it by hand. The value only changes when a new emscripten breaks compatibility, and that means rebuilding everything.
