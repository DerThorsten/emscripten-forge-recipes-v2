# astropy

## Changes

- **astropy**: `python-lzma` in run of astropy-base (`No module named '_lzma'`).
- **astropy**: the `astropy` metapackage was `noarch: python`; now built
  once per Python. `python` in host and run of `astropy-base`, `set -e` and
  `${PIP_ARGS}` in its build script.
