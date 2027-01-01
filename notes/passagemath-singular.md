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
