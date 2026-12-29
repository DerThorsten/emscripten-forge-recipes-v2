# qutip

## Changes

- **qutip, spiceypy, dynare-preprocessor-pylib, peewee**: `python` in build
  (the rule for every ported Python package; they stopped with "Version
  mismatch: host=3.14, build=3.13"). **peewee** also `python` in host: it was
  built once, without `py3xx` in the build string; `setuptools` in build.
  **qutip**, **spiceypy**, **segyio**: `${PIP_ARGS} --no-build-isolation`
  (no downloads from PyPI during the build). **spiceypy**, **shap**: the
  `cmake --version` warm-up.
  **qutip** 5.4.0 (version update, 2026-12-26): upstream builds with
  meson-python now ("Cannot import build backend 'mesonpy'"): `meson-python`
  in build instead of `setuptools` and `packaging`, the cross file is
  passed (`-Csetup-args=--cross-file=${MESON_CROSS_PYTHON_FILE}`), and
  `scipy >=1.13` as upstream asks.
