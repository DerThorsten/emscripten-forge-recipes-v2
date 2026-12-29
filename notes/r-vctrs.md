# r-vctrs

## Changes

- **r-vctrs**: back from 0.7.4 to 0.7.3, the version conda-forge has natively.
  Cross-building an R package that uses vctrs loads the native vctrs on the
  build machine, and R aborts when its version differs from the wasm one
  ("DLL version (0.7.3) does not correspond to the package version
  (0.7.4)"); r-tibble, r-purrr and everything behind them failed. The recipe
  stays below 0.7.4 (`version-updates`) until conda-forge moves; the 0.7.4
  builds were deleted from the channel.
  2026-12-26: conda-forge has 0.7.4 now, so the same error came back the
  other way round ("DLL version (0.7.4) does not correspond to the package
  version (0.7.3)", seen in the build of r-dtwclust 6.0.1): 0.7.4 again, the
  limit is `<0.7.5`. Until it is on the channel, no R package that loads
  vctrs while it is built can be built.
