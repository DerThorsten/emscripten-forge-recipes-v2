# xcanvas

## Changes

- **xcanvas**: host requirement `xwidgets >=1.0,<2` (was `>=0.31.1,<0.32`).
  The xwidgets recipe was ported at 1.0.0 (0.31.1 plus the move to xeus 7),
  so nothing on the channel matched; xcanvas 0.8.0 builds against it
  unchanged.
- **xcanvas**: ships the licenses of the static and header-only libraries it
  is built with (`license_file`).
