# maturin-test

## Changes

- **maturin-test** (new, wasm): the test maturin's own recipe cannot have. A
  native package's test environment has no wasm Python and no cross python,
  so the test there calls `maturin build` directly and passed with 1.17.0.
  maturin-test builds the same small pyo3 project
  (`maturin/tests/pyo3test`) through pip with the cross python and imports
  it. maturin lists it in `extra: test-with`, so the check of every pull
  request that changes maturin builds it with the new maturin. So automatic
  updates of maturin are on again (`allow: none` removed).
