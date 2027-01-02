# r-dtwclust

## Changes

- **r-dtwclust**: also built for R 4.6. The skip was there because a native
  package for R 4.6 was missing; none is needed any more (`notes/cross-r-base.md`).
- **r-dtwclust** (2027-01-01): the native recipe is removed; the package is
  installed by our wasm R (`notes/cross-r-base.md`).

- **r-dtwclust** 6.0.1 (version update, 2026-12-26): the native recipe
  (`recipes_native`) and the wasm recipe are updated together, they must have
  the same version (the bump bot had changed the native one only).
  `no_thread_usage.patch`, the same file in both, is made again for 6.0.1
  (`NAMESPACE` is written in another form there, and the sources include
  `R-gateways.h`); it does what it did.
- **r-dtwclust**: ships the licenses of the static libraries it is linked
  with (`license_file`).
