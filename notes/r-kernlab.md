# r-kernlab

## Changes

- **r-kernlab**: ships the licenses of the static libraries it is linked with
  (`license_file`).
- **r-kernlab**: the test sets a seed. `specc` (test_46) samples the data to
  estimate sigma; without a seed an unlucky sample made `kmeans` fail with
  "NA/NaN/Inf in foreign function call" in about one of eight builds (seen on
  wasm64, 2027-01-01). This is kernlab's own behaviour, not the wasm build.
