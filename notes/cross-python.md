# cross-python

## Known issues

- **`cross-python` has version 3.14.3** but serves every Python version.

## Changes

- **cross-python**: no `emscripten-abi` export (it compiles nothing). No
  `python =3.14` pin: the build python follows the `python` entry of
  `variant.yaml`, so one cross-python serves every Python version.
- **The build numpy has the major.minor of ours** (`numpy_version` in the
  recipe, a `run_constraints`). `activate.sh` copies the Python files of the
  host packages over those of the build environment and leaves the native
  `.so` files there, so a recipe with numpy in build and host gets a mix of
  both. When conda-forge published 2.6.0 and ours was 2.5.5, no such recipe
  could import numpy any more (`cannot import name '_monotonicity'`).
  The pull request that updates our numpy to a new minor version has to change
  `numpy_version` and raise the build number of cross-python too; nothing else
  has to be built again for it. `activate.sh` stops with an error that says so
  if the two differ.
- **noarch**: it is only scripts, so it needs no macOS build.
