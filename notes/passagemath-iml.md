# passagemath-iml

## Changes

- Ships the licenses of the static libraries it is linked with
  (`license_file`).
- Build 3: linked with `-lopenblas`, from the old repo (9428): libiml.a calls
  cblas, and the module did not load `libopenblas.so` ("cannot resolve symbol
  cblas_dgemm"). Here `openblas` is the host dependency (the old repo has
  `openblas-dev`; the headers are not needed). The test inverts a matrix with
  IML; it only imported.
