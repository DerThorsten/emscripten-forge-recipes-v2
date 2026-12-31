# primecount

## Known issues

- Threads flavor, primecount, primecountpy: primecount build 1: a thread per reported core with the caller as one (1 in a kernel), started by the first larger count and kept; it takes what it gets. Not run in a real kernel

## Upstream

- [ ] **primecount**: ends the program when a thread of its pool cannot start.
  Our patch: `primecount/patches/0001`.

## Changes

- **primecount** build 1: the threads flavor uses primecount's threads now.
  `ThreadPool.cpp` of the recipe, which does everything in the calling
  thread, replaced the thread pool in both flavors; it is only for the
  flavor without threads now. Patch `0001`: when a thread cannot start, the
  others do its work (it ended the program). New test: the same counts with
  one thread, with two, and with a pool that is empty.
- `primecount-static` installs its license into
  `share/licenses/primecount-static`; the program `primecount` ships the
  license of the static library it is linked with (`license_file`).
