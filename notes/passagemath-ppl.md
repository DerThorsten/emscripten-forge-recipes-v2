# passagemath-ppl

## Changes

- **passagemath-ppl**: was in `recipes/` unchanged with no package on the
  channel: the port run that took it (31) built it before `ppl-static`
  existed ("No candidates were found for ppl-static") and kept it anyway.
  Now as the rule for every ported Python package
  (`cross-python_${{ target_platform }}`, `${PYTHON}`, `${PIP_ARGS}`,
  `setuptools` in build). The test computes the corners of a triangle (it
  only imported).
- Ships the licenses of the static libraries it is linked with
  (`license_file`).
