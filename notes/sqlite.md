# sqlite

## Changes

- **sqlite**: built from the amalgamation (pull request 8716). Dropped the
  unused `zlib-static` dependency. Thread safe in the threaded flavor
  (`SQLITE_THREADSAFE` was hardcoded to 0).
- **sqlite**: installs its license into `share/licenses/libsqlite-static`, so
  that packages linked with it can ship it.
