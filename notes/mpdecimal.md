# mpdecimal

## Changes

- **mpdecimal**: built with `-fPIC`, and with `emmake`. `libmpdec++` was
  always compiled with `-pthread` (hardcoded upstream); in the no-threads
  flavor the compiler now removes it.
