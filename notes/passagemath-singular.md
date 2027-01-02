# passagemath-singular

## Changes

- **passagemath-singular** (new in the old repo, 5789): as the other
  passagemath packages here: `--ignore-requires-python` for Python 3.15, the
  bot's group `passagemath`, the licenses of the static libraries it is linked
  with (`license_file`). It was only imported in the test; now it computes
  with polynomials of libSingular and a Groebner basis
  (`groebner_basis("libsingular:std")`: the default algorithm talks to the
  program Singular as a process, which does not exist in a browser; there
  it fails with "'NoneType' object has no attribute 'eval'").
- Patch `0002`: libSingular did not find its libraries ("? cannot open
  `standard.lib`" at import, then "function or package 'groebner' unknown"):
  it looks next to the program Singular (there is none) and in the prefix of
  the build. On emscripten the module now sets `SINGULAR_ROOT_DIR` and
  `SINGULARPATH` to the prefix of Python before it starts libSingular (as
  polymake does); the files come with `singular-data`, a run dependency
  through `libsingular-static`. With the import-only test of the old repo
  this was not seen.
