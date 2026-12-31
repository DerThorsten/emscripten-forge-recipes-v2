# scip

## Changes

- **scip**: `libboost-headers`.
- **scip** (second try): `-include cstdlib -include cerrno` (the bundled
  amplmp headers call `exit` and use `errno` without the headers).
- **scip**: installs its license into `share/licenses/scip-static`, so that
  packages linked with it can ship it. Its zlib pin is as wide as the one in
  `variant.yaml` (major version).
