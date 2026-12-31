# xeus-pywrap

## Changes

- **xeus-pywrap**: links the static libraries of this channel's Python, as
  xeus-python does (system `libexpat.a` / `libmpdec.a`; no sqlite, openssl,
  lzma: "'$PREFIX/lib/libsqlite3.a', needed by 'xpywrap.js', missing");
  they are host requirements now. `python` in build and host, so there is
  one build per Python version (it was built for one only, and the test
  named `lib/python3.14`). **xeus-shakespearelang**: `build.sh` stops at the
  first error (`set -eux`); it only waited for xeus-pywrap.
- **xeus-pywrap**: ships the licenses of the static and header-only libraries
  it is built with (`license_file`).
