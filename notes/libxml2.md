# libxml2

## Changes

- **libxml2**: `libxml2-dev` and `libxml2-static` install their license into
  `share/licenses/<name>`, so that packages built with them can ship it.
  `libxml2` ships the licenses of the static libraries of the staging host
  (`license_file`); the staging script saves them in `library-licenses`,
  because the outputs do not have that host. The zlib pin of
  `libxml2-static` is as wide as the one in `variant.yaml`.
