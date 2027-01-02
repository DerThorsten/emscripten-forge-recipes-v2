# git2cpp

## Upstream

- [ ] `0001-Support-libgit2-2.0.patch`: the callback for the checkout progress
  returns an `int`, and ids are formatted with room for SHA256 (libgit2 2.0
  opens such repositories; 40 characters would overflow) and for an id of
  only zeros. It compiles with libgit2 1.9 too.

## Changes

- **git2cpp**: tests for a local clone, `rebase`, `stash` and `rev-list`.
- **git2cpp**: ships the licenses of the static libraries it is linked with
  (`license_file`).
