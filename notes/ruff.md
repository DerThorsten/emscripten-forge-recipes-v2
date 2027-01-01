# ruff

## Upstream

- [ ] **rayon**: the global pool falls back to the calling thread only when
  threads are "unsupported"; a thread that does not start for another reason
  (emscripten with threads in a page without shared memory: `EAGAIN`) is a
  panic in every program that uses it. Our patch for ruff:
  `ruff/patches/0004`.

## Changes

- **ruff** (new in the old repo, 9243): patch `0004`. Built with threads,
  `ruff check` and `ruff format` crashed in a page that is not cross-origin
  isolated ("The global thread pool has not been initialized.:
  ThreadPoolBuildError ... WouldBlock"). ruff now makes rayon's pool itself:
  it starts the threads first, waits (200 ms at most) for each to say that it
  runs, and gives rayon the main thread and those. Tried before and not
  working in the shell: counting the threads that start and ending them, as
  rustworkx does (hung cross-origin isolated); a pool whose missing threads
  are dropped in the spawn handler (hung not isolated: `build_global` waits
  for every thread). New test `lintFolder`: a folder with eight files.
