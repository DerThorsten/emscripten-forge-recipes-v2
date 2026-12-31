# r-igraph

## Changes

- **r-igraph**: no `llvm-toolchain_<platform>` (it has no Fortran of its own;
  the other linker was only needed for the old arpack). New test:
  `eigen_centrality`, which goes through arpack. `sed -i.bak` (macOS).
- **r-igraph**: ships the licenses of the static libraries it is linked with
  (`license_file`).
