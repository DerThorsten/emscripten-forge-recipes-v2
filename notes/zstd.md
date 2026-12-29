# zstd

## Changes

- **zstd**: multi-threading was hardcoded off; it follows the flavor, and the
  test compresses with worker threads in the threaded flavor.
  Build 1: `zstdConfig.cmake` can be read twice (as in the old repo).
