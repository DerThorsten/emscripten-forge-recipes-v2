# generic-testing

## Changes

- **generic-testing**: version 0.4.0 from pull request 8716, plus three checks:
  a package with compiled files depends on exactly one `emscripten-abi`; a
  package pinned to `pthreads` is really compiled with `-pthread` (and the
  reverse, without the `--allow-pthread` flag); a package that depends on
  `python` also depends on `python_abi`.
- **generic-testing** (0.5.0 build 1): only a `*.a` file that is an `ar`
  archive is checked as a static library (old repo 8978), and only such a
  file counts as compiled for the `emscripten-abi` pin check (ours). Taken
  by hand: `port update` also wanted to undo everything that is only here
  (the bitcode and thread checks in `check_lib.py`, their tests, the help
  text of `--allow-pthread`), because the commit recorded in `ported.json`
  was a pull request branch of the old repo that already had some of it.
