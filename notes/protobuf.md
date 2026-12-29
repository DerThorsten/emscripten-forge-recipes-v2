# protobuf

## Changes

- **protobuf** (the Python package) 7.37.1 (version update, 2026-12-26):
  the test only imported `google.protobuf.descriptor`. It now also checks
  that the compiled implementation is used (`api_implementation.Type()` is
  `upb`), round trips `Timestamp` and `Struct` (binary and JSON) and
  64-bit integer fields. No recipe here requires `protobuf`; it is the
  same version as `libprotobuf-static` (7.37.1).
