# passagemath-pari

## Changes

- **passagemath-pari** (new in the old repo, 5789): as the other passagemath
  packages here: `--ignore-requires-python` for Python 3.15, the bot's group
  `passagemath`, the licenses of the static libraries it is linked with
  (`license_file`). No run dependency on `gmp-static`, `readline-static`,
  `ncurses-static` and `pari-static`: they are linked into the modules. The
  old repo removed the link `lib/terminfo` from ncurses because of that run
  dependency; not needed here. It was only imported in the test; now PARI
  computes (that needs `pari-static` built with `--disable-mmap`, see
  `notes/pari.md`), with threads also in a thread.
