# pytensor-base

## Known issues

- **pytensor-base: not for Python 3.15** (upstream asks for `<3.15`).

## Changes

- **pytensor-base**: `python` in build (cross-python: "Version mismatch:
  host=3.14, build=3.15") and in run; not built for Python 3.15 (pytensor
  3.3 asks for `<3.15`).
  3.4.1 (version update, 2026-12-26): the patch
  `0004-use-target-sized-numba-indices` is gone, 3.4.1 has it
  (`vectorize_codegen.py` uses `types.intp`). Built for Python 3.15 too
  (3.4 asks for `<3.16`). `etuples`, `logical-unification`, `minikanren`
  and `cons` are no run requirements any more: 3.4.1 does not list or
  import them.
