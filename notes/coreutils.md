# coreutils

## Changes

- **coreutils** (build 5), **awk**: ported unchanged; the threads variants
  pass with the patched tester.
  9.12 -> 9.13 from the old repo (`emforge port update`): the touch patch
  `0004` was refreshed there; build number back to 0 (the merge had our 5
  against the old repo's 0). Nothing depends on it.
