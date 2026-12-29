# geogram

## Changes

- **geogram**: `-include alloca.h -include cstdlib` (nanobind calls
  `alloca`, `malloc`, `free` and `abort` without the headers).
