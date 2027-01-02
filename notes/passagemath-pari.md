# passagemath-pari

## Changes

- **passagemath-pari** (new in the old repo, 5789): as the other passagemath
  packages here: `--ignore-requires-python` for Python 3.15, the bot's group
  `passagemath`, the licenses of the static libraries it is linked with
  (`license_file`). No run dependency on `gmp-static`, `readline-static`,
  `ncurses-static` and `pari-static`. The old repo removed the link
  `lib/terminfo` from ncurses because of that run dependency; not needed
  here. It was only imported in the test; now PARI computes (that needs PARI
  built with `--disable-mmap`, see `notes/pari.md`), with threads also in a
  thread.
- Linked with the shared library `libpari` (new output of the pari recipe),
  not with `pari-static` as in the old repo. With `libpari.a` each of the
  extension modules (cypari2's `pari_instance`, `gen`, `stack`, ..., and
  sage's) had a PARI of its own: `pari_init` ran in one, so only that one had
  a stack (`avma`, `pari_mainstack`), and an object made there and used in
  another module met a PARI that was never started. The test that computes
  crashed the page ("memory access out of bounds", "table index is out of
  bounds", in CI "Target crashed"); the import-only test of the old repo
  never got that far.
