# liblzma

## Changes

- **liblzma**: removed the deprecated `-sUSE_PTHREADS=0` (it contradicts the
  `-pthread` of the threaded flavor); `--disable-threads` follows the flavor.
- **liblzma** (`liblzma-static`): installs its license into
  `share/licenses/liblzma-static`, so that packages linked with it can ship it.
- **liblzma** (`liblzma-static`, build 3): license `LicenseRef-Public-Domain`
  instead of `0BSD AND LGPL-2.1-or-later AND GPL-2.0-or-later`. The old
  string was the one of all of XZ Utils; the package has only liblzma, which
  `COPYING` of 5.4.0 puts in the public domain. With the old string
  `emforge licenses` flagged everything linked with it (python, r-main, ...).
