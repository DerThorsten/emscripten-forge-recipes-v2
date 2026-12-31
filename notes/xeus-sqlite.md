# xeus-sqlite

## Changes

- **xeus-sqlite**: the package has only the kernel (`bin/`, `share/jupyter/`).
  `libxeus-sqlite.a` and its headers and cmake files are left out: nothing
  uses them, and a package with a static library would have to be `-static`.
- **xeus-sqlite**: ships the licenses of the static and header-only libraries
  it is built with (`license_file`).
