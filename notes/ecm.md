# ecm

## Changes

- **ecm**: only the library and `bin/ecm` are built (`noinst_PROGRAMS=`).
  `LucasChainGen`, which is not installed, did not link with threads
  ("initial memory too small, 1633125152 bytes needed": its static data
  against the fixed initial memory of a threaded build). New test: P-1
  factors a number with `bin/ecm` in node. Build 1: the test showed that
  `bin/ecm` stopped at once in both flavors (gmp, next entry).
- **ecm** build 2: `libecm.a` had the file `libgmp.a` as a member
  (`--with-gmp`), so no side module could link it. With threads, the
  temporary number of `schoen_strass.c` is one per thread again
  (`THREAD_SAFE_GT=0` was set in both flavors).
- **ecm** build 3: installs its license into `share/licenses/ecm-static`, so
  that packages linked with it can ship it.
