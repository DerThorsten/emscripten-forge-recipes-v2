# docling-parse

## Changes

- **docling-parse** (new): source from PyPI instead of a git tag (same files);
  `docling-core >=2.109` as upstream says; `tabulate` dropped from run (only
  a development dependency). `threads.patch`: the default number of threads
  is one per core (was 4), and when fewer threads can be started than asked
  for, those that did start decode all pages; without any `has_tasks` raises
  and can be called again. Tests: pages decoded and rendered in parallel.
- **docling-parse** (build 1): ships the licenses of the static and
  header-only libraries it is built with (`license_file`).
