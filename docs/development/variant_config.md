# Variant configuration

Similar to conda-forge, emscripten-forge keeps its pins and variants in the root of the recipes repository, in two files:

- `variant.yaml`: the build variants (Python, R, compilers, the emscripten ABI), for all recipes.
- `pins.yaml`: the pin of every wasm package. `emforge` builds only wasm recipes with it. A native recipe that needs `zlib` or `sed` gets conda-forge's, not a version we pin for wasm.

`emforge` passes them to `rattler-build`; both follow the [rattler-build variant configuration](https://rattler-build.prefix.dev/latest/variants/) format.

The two files serve three purposes:

1. Globally pin package versions used across recipes.
2. List the variants a recipe is built in (Python versions, with and without threads).
3. Select compilers and the emscripten ABI.

## Global pins

Package pins are specified as:

```yaml
# ...
libboost-headers: [1.92.*]
openblas: [0.3.*]
zlib-static: [1.*]
# ...
```

When a recipe depends on a package without a version constraint, rattler-build applies the pin from `pins.yaml`.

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

Every wasm package has a pin, with one value. `pixi run emforge lint` fails if one is missing; `pixi run emforge pin` writes it (add it together with the recipe).
Only Python, R and the compilers have several values (see "Variants" below); `python_dev` and `libpython_static` are tied to `python` with `zip_keys`.

A pin is as wide as the package stays compatible: `1.*`, or `1.92.*` if a minor version may break something. We take the width conda-forge uses where it pins the package, otherwise the major version (the minor one for `0.x`).
`pin_compatible` in the recipes that use the package, and the package's own `run_exports`, keep the same number of version parts (`upper_bound="x"` for `1.*`, `"x.x"` for `1.92.*`); `emforge lint` checks that (rule `pin-width`).

A new version inside the pin is used by the next build of each recipe. A newer one is published too, but nothing is built with it until the pin moves; moving it rebuilds what uses the package (see "Migrations" in {doc}`ci`).

## Static and header-only packages

The code of a static library or a header-only package ends up inside what is built with it. `emforge.toml` names them (`static`, `header_only`); `emforge verify` compares the lists with what the built packages contain.

- A package with a static library must be named `*-static` (and a shared build of the same library is the name without it).
- It installs its license into `share/licenses/<package name>/`.
- A package built with one has `${{ PREFIX }}/share/licenses/*/*` in its `license_file`, so it ships the licenses of what is linked into it (`info/licenses/<library>/`). `emforge lint` checks that (rule `license`).
- `pixi run emforge licenses` lists, per package, the licenses of what is linked into it, and flags a library with a stronger copyleft license than the package declares.
- A migration rebuilds everything that has the package's code inside, not only what names it.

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
