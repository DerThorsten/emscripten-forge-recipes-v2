# mpsolve

## Upstream

- [ ] **MPSolve**: a thread that cannot be started is ignored (the pool then
  waits forever); the parser calls the lexer with a wrong signature. Our
  patches: `mpsolve/patches` 0001, 0002.

## Changes

- **mpsolve** (`mpsolve-static`): solves with a pool of threads.
  - The old recipe changed the source to "1 core", so there were never
    threads. Dropped; patch `0002` instead: the pool goes on with the threads
    that could be started, and without any the caller does the work (this is
    also what the flavor without threads does).
  - The `sed` edits of the grammar are patch `0001`.
  - Compiled with `-O2` (setting `CFLAGS` had dropped configure's default).
  - New test: solves two polynomials with both algorithms, with 3, 2, 1 and
    0 threads that can be started, and counts the threads.
- **mpsolve**: installs its license into `share/licenses/mpsolve-static`, so
  that packages linked with it can ship it.
