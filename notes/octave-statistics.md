# octave-statistics

## Changes

- **octave-statistics**: two demo texts are not installed
  (`demos/prob.BetaDistribution.a`, `demos/prob.GammaDistribution.a`: the
  demos of the property `a`). generic-testing took them for static
  libraries ("llvm-readobj: The file was not recognized as a valid object
  file"). Build 1 installs them again: generic-testing 0.5.0 build 1 no
  longer takes them for libraries.
