# cocoalib

## Changes

- **cocoalib**: compiled with `-include iterator` (`std::back_inserter` in
  `SparsePolyOps-vector.C` without `<iterator>`; the missing-header cause
  above). The Makefiles called the `ar` of the build machine; now `emar`
  (on macOS `libcocoa.a` came out with 96 bytes, and the old test only
  checked that the file exists). New test: a program multiplies polynomials
  in QQ[x,y], in node.
- **cocoalib** (build 3): installs its license into
  `share/licenses/cocoalib-static`, so that packages linked with it can ship
  it.
