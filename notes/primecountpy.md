# primecountpy

## Changes

- **primecountpy** (new in the old repo): `primecount-static` with threads:
  one per core, the calling one included, so one is taken from the pool of a
  kernel and kept. The test checks this, `prime_pi_128` with numbers above
  32 bit, and a call in a Python thread. The first import has to be in the
  main thread, on every platform: cysignals sets a signal handler.
- Ships the licenses of the static libraries it is linked with
  (`license_file`).
