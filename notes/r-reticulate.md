# r-reticulate

## Known issues

- **reticulate with a shared libpython:** branches exist, not reviewed.

## Changes

- **r-reticulate** (1.46.0, new here, not a port of the old recipe): from
  the CRAN source with three patches, instead of the fork
  `DerThorsten/reticulate` (branch `web-reticulate-py314`). It loads
  `lib/libpythonX.Y.so` with `dlopen`, as reticulate does on every other
  platform, in the normal R. `libpython` is a run requirement (it brings
  `python`); there is no Python in build or host (reticulate has its own
  declarations of the C API), so there is one build for all Python versions
  and the installed `libpython` decides which one runs. The patches:
  - `0001`: Python's configuration comes from the files of the environment
    (`<prefix>/lib/libpythonX.Y.so`, prefix from `PYTHONHOME`,
    `RETICULATE_PYTHON` or `R_HOME`) instead of from running
    `python config.py`: R cannot start a process. `Py_ssize_t` is `int` on
    wasm32.
  - `0002`: what would create, change or select a Python environment
    (`py_install`, `virtualenv_*`, `conda_*`, uv / `py_require`'s
    environments, `use_python` and relatives when required) stops with a
    clear error. Nothing is removed.
  - `0003`: a Python int that does not fit an R integer (2^31 or more)
    becomes an R double. On wasm32 it left a Python exception set; on wasm64
    it was cut off to 32 bit and arrived as NA. On wasm32 numpy's int32
    arrays are R integers again.
  `LICENSE` is the file of the repository's `v1.46.0` tag (the CRAN source
  has none, R ships no Apache-2.0 text). The test starts Python through the
  public API with nothing configured (conversions, callbacks both ways,
  numpy, errors, sqlite3). `r-testthat` and what it needs are not ported,
  so reticulate's own test suite is not a recipe test.
  1.48.0 (version update, 2026-12-26): `0003` is gone, 1.48.0 has both
  parts (`py_long_as_int` with `PyLong_AsLongAndOverflow`; `NPY_LONG` is an
  R integer where a C long has 32 bit). `0002`: the check in `uv_binary()`
  moved with the function from `R/py_require.R` to `R/uv.R`. The test
  expects `py_eval("[1, 2**40]")` as the double vector `c(1, 2^40)`, which
  is what 1.48.0 returns for a list of ints with one that does not fit an R
  integer (1.46.0: a list of an integer and a double).
  Gone compared with the old repo (none of it was ported to this repo, so
  nothing is deleted here): `python-dev` and `numpy` in host and a build per
  Python version; the run requirements `r-py` and
  `r-main-module-abi * *static_libpython*`; the constraint on `xeus-r`.
  What the old repo had only for this and what need not be ported:
  the `RPY` executable (r-base patch `0015` and output `r-py`), the
  `static_libpython` variants of `r-main` and `xeus-r` (with xeus-r patch
  `0001-Set-python-libs-from-env`), the marker package `r-main-module-abi`,
  the variant key `r_main_module_static_libpython`, and `run_r_test --rpy`
  (`USE_RPY` in `Rtester.js`, still there).
