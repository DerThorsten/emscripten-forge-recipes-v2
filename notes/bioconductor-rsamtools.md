# bioconductor-rsamtools

## Changes

- **bioconductor-rsamtools**: also built for R 4.6. The skip was there because a native
  package for R 4.6 was missing; none is needed any more (`notes/cross-r-base.md`).
- **bioconductor-rsamtools**: no `bioconductor-genomicranges` in `build:`.
  Ours is noarch, so the build environment took it too (first channel), and
  it asks for IRanges >= 2.47.3 while bioconda's native one is 2.46 ("no
  candidates were found"). It is not needed there: the build environment
  only gives the native libraries of the packages R loads, and
  GenomicRanges has none. The same will happen to every recipe that has a
  noarch package of ours with compiled dependencies in `build:`.
- **bioconductor-rsamtools** (build 1): ships the licenses of the static
  libraries it is linked with (`license_file`).
