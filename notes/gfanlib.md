# gfanlib

## Upstream

- [ ] **gfanlib**: `Matrix * Matrix` does not compile; a thread that cannot be
  started ends the program; bare `ar` in the Makefile. Our patches:
  `gfanlib/patches` 0001 to 0003.

## Changes

- **gfanlib** (`gfanlib-static`): patch `0002`: `mixedVolume` goes on with the
  threads that could be started (it ended with an exception while the started
  threads used freed memory). Patch `0003`: the library was made with the `ar`
  of the build machine (empty on a Mac). Compiled with `-O2`. The test also
  computes a mixed volume, serial and with 4 to 0 threads that can be started.
- **gfanlib** (`gfanlib-static`): installs its license into
  `share/licenses/gfanlib-static`, so that packages linked with it can ship it.
