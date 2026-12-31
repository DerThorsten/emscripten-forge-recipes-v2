# form

## Changes

- **form** (build 1): rebuilt against gmp build 1. It is the one package on
  the channel that calls gmp's scanf functions (`gmp_sscanf` in
  `sources/float.c`), which trapped with gmp build 0. Searched: the sources
  of all 60 packages that need gmp. cadabra2, cypari, gmpy2 and python-igraph
  carry gmp's scanf code in their extension module but do not call it; they
  get the fixed gmp with their next build.
- **form** (build 2): ships the licenses of the static libraries it is linked
  with (`license_file`).
