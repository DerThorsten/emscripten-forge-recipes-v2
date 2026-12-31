# passagemath-homfly

## Changes

- **passagemath-homfly** (new in the old repo, 9341): 10.8.16, the version
  of the other passagemath packages here (the old repo has 10.8.17, and
  `passagemath-abi` must match). `--ignore-requires-python` and no version
  updates by the bot, as passagemath-nauty. No run dependency on
  `libhomfly-static`: the library is linked into the module.
- Ships the licenses of the static libraries it is linked with
  (`license_file`).
