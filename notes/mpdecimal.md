# mpdecimal

## Changes

- **mpdecimal**: built with `-fPIC`, and with `emmake`. `libmpdec++` was
  always compiled with `-pthread` (hardcoded upstream); in the no-threads
  flavor the compiler now removes it.
- **mpdecimal**: installs its license into `share/licenses/mpdecimal-static`,
  so that packages linked with it can ship it.
