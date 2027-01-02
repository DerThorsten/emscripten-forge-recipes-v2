# ncurses

## Changes

- **ncurses**: installs its license into `share/licenses/ncurses-static`, so
  that packages linked with it can ship it.
- The old repo (5789) deletes the link `lib/terminfo`, because empack cannot
  pack links and its passagemath-pari has `ncurses-static` as a run
  dependency. Not taken: here no package needs `ncurses-static` at runtime.
