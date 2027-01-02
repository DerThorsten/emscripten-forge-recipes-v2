# libiconv

## Changes

- **libiconv** (`libiconv-static`): installs its license into
  `share/licenses/libiconv-static`, so that packages linked with it can ship
  it.
- License: LGPL-2.1-or-later (every source file of the library); the old
  repo said -only. The program `bin/iconv`, also in the package, is
  GPL-3.0-or-later (README, "Copyright"); it is not linked into anything.
