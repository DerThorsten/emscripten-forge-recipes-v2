# macaulay2

## Upstream

- [ ] **Macaulay2**: aborts if a thread cannot be started (supervisor, and
  `cytools/computeGV.cpp` with an exception). Our patch: `macaulay2/patches`
  0002.

## Changes

- **macaulay2**: with threads (the old recipe took them out).
  - About 40 `sed`/`awk` edits are now patch `0001` (build) and `0002`
    (threads). The generated `__prepare()` calls in `main.cpp` are gone:
    upstream's constructors work once nothing can collect before `main`.
  - `gc_malloc.c` stands in for libgc, whose collection had to be switched off
    (it cannot see local variables) and which is not safe with threads here.
  - Threads: the interpreter stays in the main thread; `schedule` runs tasks
    in as many threads as there are cores, or fewer if they do not start (it
    aborted). Without threads `schedule` gives Macaulay2's own error. TBB and
    the `cytools` code have threads too.
  - Memory starts small and grows (was 2 GB from the start).
  - The large files are only in `bin/macaulay2/` (were in `bin/` a second
    time, under the same names as those of macaulay2-vanilla). The page's
    files are pinned to a commit.
  - In a page a pool of 4 workers starts with the program
    (`Module.pthreadPoolSize`). With 2 cores the task threads, TBB and mpsolve
    ask for 5 threads at the same time; mpsolve goes on with those it gets.
  - New tests: known results for each large library; two tasks that wait for
    each other; both in node and in Chromium.
- **macaulay2**: ships the licenses of the static libraries it is linked with
  (`license_file`).
