# r-multicool

## Changes

- **r-multicool** 1.0.2 (build 1), **r-ks** 1.15.4 (build 1): built for R 4.6
  too (both had `skip: r_base >= 4.6.0`; r-ks therefore had 4 packages
  instead of 8). r-multicool: the patch that removes `-pthread` from
  `src/Makevars` is gone: the compiler of the flavor without threads drops
  the flag, the other one needs it (`allPerm(nThreads = )` starts threads).
  Its test checks results now, also with several threads against one; C++
  compiler listed.
