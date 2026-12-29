# ppl

## Changes

- **ppl**: `gmp-static` is a run dependency (`ppl.hh` includes `gmpxx.h`;
  found by the new test, which builds a polyhedron and maximizes over it).
  `build.sh` stops at the first error (`set -e`).
