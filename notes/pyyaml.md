# pyyaml

## Changes

- **pyyaml**: C compiler added (it had none: no `emscripten-abi` pin).
  Build 1 has the C extension (`yaml.CSafeLoader`, `yaml.CSafeDumper`,
  libyaml): build 0 was pure Python, because without `cython` in the build
  environment pyyaml leaves its extension out without an error.
  `PYYAML_FORCE_LIBYAML=1` makes that an error now; the test asserts
  `yaml.__with_libyaml__` (was: import only).
- **pyyaml**: ships the licenses of the static libraries it is linked with
  (`license_file`).
