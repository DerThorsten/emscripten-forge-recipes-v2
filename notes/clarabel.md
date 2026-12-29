# clarabel

## Changes

- **clarabel**: `crossenv`, `cargo-bundle-licenses`, `setuptools-rust` and
  the run dependency `cffi` removed (not used); `scipy` / `openblas` no
  longer repeated in the test requirements (scipy is a run dependency, and
  BLAS / LAPACK come from scipy at run time); a second test solves an SDP,
  the part that needs LAPACK.
