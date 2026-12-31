# cpuinfo

## Changes

- **cpuinfo, lie, gap, singular, polymake, ...** (ported with `port try`):
  `python` in build becomes `python >=3.12` (port fix): Python is only a
  build tool there; without a version it is a variant and the package
  would be built once per Python.
- **cpuinfo** (build 3): installs its license into
  `share/licenses/cpuinfo-static`, so that packages linked with it can ship it.
