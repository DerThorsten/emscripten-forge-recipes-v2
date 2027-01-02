# r-rvinecopulib

## Changes

- **r-rvinecopulib**: also built for R 4.6. The skip was there because a native
  package for R 4.6 was missing; none is needed any more (`notes/cross-r-base.md`).
- **r-rvinecopulib**: a test that fits with one core and with four.
  1.0.0.1.0 (version update, 2026-12-28): the "disable multi-threading" patch
  (a rewritten thread pool, to do without RcppThread) is replaced by a small
  one: both flavors use RcppThread, and without threads its pool has no
  workers. Second patch: `vine(cores = 2)` fits the margins in forked
  processes since 1.0, which emscripten does not have; they are fitted one
  after the other, as on Windows.
