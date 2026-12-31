# onetbb

## Known issues

- Threads flavor, onetbb-static: not checked: nothing uses it

## Changes

- **onetbb** (`onetbb-static`) 2023.2.0 -> 2023.3.0 from the old repo
  (`emforge port update`): version and checksum only. Ours on top: the test
  program was a Release build, so every `assert` in it was empty and it
  could not fail; it now undefines `NDEBUG`. With the asserts on,
  `max_concurrency == 1` holds only without threads (the threads flavor
  reports the cores of the machine under node). Nothing depends on it. What
  oneTBB does when a worker thread cannot start is still not checked
  (KNOWN_ISSUES.md).
- **onetbb**: installs its license into `share/licenses/onetbb-static`, so
  that packages linked with it can ship it.
