# cross-python

## Known issues

- **`cross-python` has version 3.14.3** but serves every Python version.

## Changes

- **cross-python**: no `emscripten-abi` export (it compiles nothing). No
  `python =3.14` pin: the build python follows the `python` entry of
  `variant.yaml`, so one cross-python serves every Python version.
