# gf2x

## Changes

- **gf2x**: no compiler of the build machine. `configure` wanted one
  (`CC_FOR_BUILD=cc`) and checked it with a program that calls `exit()`
  without a declaration, which gcc 14 and clang refuse. It is only used for
  the tuning programs in `src/`; the two macros are taken out of
  `configure.ac` and `src/` and `tests/` are not built (`SUBDIRS`). New
  test: multiplies two polynomials.
- **gf2x** (`gf2x-static`): installs its license into
  `share/licenses/gf2x-static`, so that packages linked with it can ship it.
