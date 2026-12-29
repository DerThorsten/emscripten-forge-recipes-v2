# scip

## Changes

- **scip**: `libboost-headers`.
- **scip** (second try): `-include cstdlib -include cerrno` (the bundled
  amplmp headers call `exit` and use `errno` without the headers).
