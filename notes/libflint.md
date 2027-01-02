# libflint

## Changes

- **libflint** (`libflint-static`): installs its license into
  `share/licenses/libflint-static`, so that packages linked with it can ship
  it.
- Build 4: the patch of the old repo (5789) that makes the tables `mod63`,
  `mod64`, `mod65` of `is_square.c` static. They were global symbols, which a
  module linked with libflint and another library with the same names
  (passagemath-pari, with `--allow-multiple-definition`) would share.
