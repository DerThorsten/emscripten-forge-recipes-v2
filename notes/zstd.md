# zstd

## Changes

- **zstd**: multi-threading was hardcoded off; it follows the flavor, and the
  test compresses with worker threads in the threaded flavor.
  Build 1: `zstdConfig.cmake` can be read twice (as in the old repo).
- **zstd**: installs its license into `share/licenses/zstd-static`, so that
  packages linked with it can ship it.
