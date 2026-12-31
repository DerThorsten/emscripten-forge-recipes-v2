# liblzma

## Changes

- **liblzma**: removed the deprecated `-sUSE_PTHREADS=0` (it contradicts the
  `-pthread` of the threaded flavor); `--disable-threads` follows the flavor.
- **liblzma** (`liblzma-static`): installs its license into
  `share/licenses/liblzma-static`, so that packages linked with it can ship it.
