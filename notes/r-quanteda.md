# r-quanteda

## Changes

- **r-quanteda**: also built for R 4.6. conda-forge has r-stopwords for it
  now, which needs our r-usethis for R 4.6.
- **r-quanteda, r-sweater**: C and C++ compiler both listed;
  **r-sweater**: `cross-r-base ==${{ r_base }}`.
- **r-quanteda**: ships the licenses of the static libraries it is linked
  with (`license_file`).
