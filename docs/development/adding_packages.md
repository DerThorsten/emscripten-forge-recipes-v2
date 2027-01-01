# Adding packages

To add a new package to emscripten-forge, open a Pull Request in the recipes repository.
The recipe format is described in the [rattler-build recipe file reference](https://rattler-build.prefix.dev/latest/reference/recipe_file/).

This page describes the **7x** generation (channel `emscripten-forge/7x-experimental`, emscripten 7). It is still in development.

## Where to put recipes

- `recipes/recipes_wasm/`: packages for `emscripten-wasm32` and `emscripten-wasm64`
- `recipes/recipes_native/`: native tooling used during builds (compilers, `cross-python`, testers, etc.). Every recipe there must build for both linux-64 and osx-arm64.

Put new wasm packages under `recipes/recipes_wasm/<name>/`. Recipes may be nested in subfolders. A recipe is known by the name of its package, not by its folder.

A recipe that exists in the 6x repository is not copied by hand: `pixi run emforge port add <folder in the old repository>` copies it and remembers where it came from, so that later fixes from there can be merged in with `emforge port update`.

## Conventions for all packages

- Prefer package names that match [conda-forge](https://conda-forge.org/) when both ecosystems ship the same project.
- Do not mix static and shared libraries in the same package output. Split them into separate outputs (for example `libzlib` / `libzlib-static`).
- Shared libraries need `run_exports`.
- Shared libraries are unversioned: `lib/libfoo.so`, a real file, no `libfoo.so.1.2.3` and no symlinks. The compiler package tells CMake so; `generic-testing` fails a package that ships a versioned library.
- Static library packages must end with `*-static` and are listed under `static` in `emforge.toml` (header-only packages under `header_only`). They install their license into `share/licenses/<package name>/`; what is built with them adds `${{ PREFIX }}/share/licenses/*/*` to its `license_file`. Consumers should use `pin_compatible`, and every new package gets a pin in `pins.yaml` (`pixi run emforge pin`). See {doc}`variant_config`.
- Every package with compiled code is built with and without threads. Most recipes need nothing for that; see {doc}`threads`.
- Prefer our own package of a library over a copy bundled in another project's sources.
- A package that only works on wasm is not `noarch`, even if it is pure Python.
- Include `generic-testing` in addition to package-specific tests:

```yaml
tests:
- script: generic-testing
  requirements:
    build:
    - generic-testing
```

- If only a package that uses yours can show that it works (a static library, a build tool), name a small one: `extra: test-with: [<package>]`. Pull requests that change your recipe then build and test that one too, see {doc}`ci`.
- Both `emscripten-wasm32` and `emscripten-wasm64` are built.
- Check the recipes before opening the pull request: `pixi run emforge lint`.

## C/C++ packages

### CMake

Use `emcmake` / `emmake` and pass `${CMAKE_ARGS}` so the toolchain picks up the cross-compilation settings:

```bash
emcmake cmake ${CMAKE_ARGS} -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON

emmake cmake --build build --target install -j${CPU_COUNT}
```

For normal shared libraries, do **not** use `overwriteProp.cmake` or hard-code `-sSIDE_MODULE=1` / `-sWASM_BIGINT`. `-shared` / `BUILD_SHARED_LIBS=ON` produces real shared libraries.

Example recipes in this repository:

* `recipes/recipes_wasm/zlib` (shared + static outputs)
* `recipes/recipes_wasm/xeus`

### Configure / Make

Replace `./configure` with `emconfigure ./configure` (see the [emscripten documentation](https://emscripten.org/docs/compiling/Building-Projects.html#integrating-with-a-build-system)).

## Python packages

Python packages are built once per Python version in `variant.yaml` (3.14 and 3.15). A recipe does not name a version; it only lists `python`.

The `python` package comes without the modules that need another library. A recipe that uses one of them at build, run or test time has to require it: `python-ssl`, `python-sqlite3`, `python-lzma`, `python-cjkcodecs`. `python-dev` is `python` plus the static `libpython`; only a package that links against `libpython` needs it.

### pip / setuptools

For a simple extension module, requirements usually look like:

```yaml
requirements:
  build:
  - python
  - cross-python_${{ target_platform }}
  - ${{ compiler("c") }}
  - pip
  host:
  - python
  run:
  - python
```

Build with:

```bash
${PYTHON} -m pip install . ${PIP_ARGS}
```

Add `pytester` and `generic-testing` for tests:

```yaml
tests:
- script:
  - pytester
  - generic-testing
  requirements:
    build:
    - pytester
    - generic-testing
    run:
    - pytester-run
  files:
    recipe:
    - test_bitarray.py
```

Example recipes:

* [bitarray](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/bitarray)

### meson

Meson packages should use the cross file provided by `cross-python` via `$MESON_CROSS_PYTHON_FILE`. Do not ship a hand-rolled `emscripten.meson.cross` in the recipe.

```yaml
requirements:
  build:
  - ${{ compiler('cxx') }}
  - cross-python_${{ target_platform }}
  - meson-python
  - pip
  - python
  host:
  - python
```

```bash
${PYTHON} -m pip install . ${PIP_ARGS} \
    -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE"
```

Example recipes in this repository:

* `recipes/recipes_wasm/numpy`
* `recipes/recipes_wasm/scipy` (with Fortran and OpenBLAS)

### rust

Building Rust packages with PyO3 / maturin typically works out of the box. Prefer `rust-nightly` and `maturin`:

```yaml
requirements:
  build:
  - cross-python_${{ target_platform }}
  - rust-nightly
  - maturin
  host:
  - python-dev
```

Some packages also need `cffi` and/or `setuptools-rust`. Build with `${PYTHON} -m pip install . ${PIP_ARGS}` (or the package-specific maturin/pip invocation used by similar recipes).

Example recipes:

* [pydantic-core](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/pydantic-core)
* [cryptography](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/cryptography)
* [pycrdt](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/pycrdt)

### `noarch: python`

`noarch: python` packages should normally be submitted to [conda-forge/staged-recipes](https://github.com/conda-forge/staged-recipes). Prefer that path whenever possible.

If packaging on conda-forge is not possible for some reason, add the recipe here and follow [CFEP-25](https://github.com/conda-forge/cfep/blob/main/cfep-25.md):

```yaml
requirements:
  build:
  - python =${{ python_min }}
  host:
  - python =${{ python_min }}
  run:
  - python >=${{ python_min }}
```

Install with the native build Python (cross-python cannot be activated for `target_platform=noarch`), and run generic testing with `target_platform=${{ host_platform }} generic-testing`. See [zarr](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/zarr).

## R packages

An R package is installed by our own wasm R, which node runs as a program of
the build machine: `$R` is `$PREFIX/lib/R/bin/R` of the `r-base` in `host`.
`cross-r-base` only sets the variables (`R`, `R_ARGS`) and the Fortran
compiler; there is no native R. The R dependencies of a package are the wasm
packages in `host`.

For a package without other R dependencies:

```yaml
build:
  script: $R CMD INSTALL $R_ARGS .

requirements:
  build:
  - cross-r-base ==${{ r_base }}
  - ${{ compiler("c") }}
  host:
  - r-base ==${{ r_base }}
```

Provide multiple source URLs, the CRAN mirrors are often flaky:

```yaml
source:
  url:
  - https://cran.r-project.org/src/contrib/${{ name }}_${{ version }}.tar.gz
  - https://cloud.r-project.org/src/contrib/${{ name }}_${{ version }}.tar.gz
  - https://cran.r-project.org/src/contrib/Archive/${{ name }}/${{ name }}_${{ version }}.tar.gz
```

R dependencies such as [Rcpp](https://cran.r-project.org/web/packages/Rcpp/index.html) must appear in `host` and `run`, not in `build` (older recipes still list them there; that native package is no longer used):

```yaml
requirements:
  build:
  - cross-r-base ==${{ r_base }}
  - ${{ compiler("c") }}
  - ${{ compiler("cxx") }}
  host:
  - r-base ==${{ r_base }}
  - r-rcpp
  run:
  - r-rcpp
```

Tests typically check package contents and run a script via `r-wasm-tester`, plus `generic-testing`:

```yaml
tests:
- package_contents:
    lib:
    - R/library/${{ name }}/libs/${{ name }}.so
- script:
  - run_r_test test_${{ name }}.R
  - generic-testing
  files:
    recipe:
    - test_${{ name }}.R
  requirements:
    build:
    - r-wasm-tester
    - generic-testing
```

Example recipes:

* [r-yaml](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/r-yaml)
* [r-plyr](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/r-plyr)

## Octave packages

Octave packages are named `octave-<pkg>`.

```yaml
context:
  name: image
  version: 2.20.1

package:
  name: octave-${{ name }}
  version: ${{ version }}

requirements:
  build:
  - ${{ compiler('c') }}
  - make
  host:
  - octave
```

Build with the packaged `mkoctfile` and install into `$PREFIX/share/octave/packages/`:

```bash
export OCTAVE_HOME="$PREFIX"
export MKOCTFILE="$PREFIX/bin/$HOST-mkoctfile"
export CC=emcc
export CXX=em++

PKG_DIR="$PREFIX/share/octave/packages/image-${PKG_VERSION}"
# copy DESCRIPTION / COPYING / INDEX / .m sources, then build and install .oct files
```

For testing, run a `.m` script with `octave-cli` and include `generic-testing`:

```yaml
tests:
- package_contents:
    files:
    - share/octave/packages/${{ name }}-${{ version }}/imgetfile.m
- script:
  - node "$PREFIX/bin/octave-cli" "./image.m"
  - generic-testing
  files:
    recipe:
    - image.m
  requirements:
    build:
    - nodejs
    - generic-testing
```

Example recipes:

* [octave-image](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/octave-image)
* [octave-datatypes](https://github.com/emscripten-forge/recipes/tree/emscripten-6x/recipes/recipes_wasm/octave-datatypes)

## Fortran

Packages that need the Flang runtime should depend on `libflang-rt-static` (and pin it with `pin_compatible` when it is a run dependency). See `recipes/recipes_wasm/openblas` and `recipes/recipes_wasm/scipy` in this repository; both are also built with threads.

```yaml
requirements:
  build:
  - ${{ compiler('fortran') }}
  - ${{ compiler('c') }}
  host:
  - libflang-rt-static
  run:
  - ${{ pin_compatible('libflang-rt-static', lower_bound='x.x', upper_bound='x.x') }}
```
