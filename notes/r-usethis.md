# r-usethis

## Changes

- **r-usethis** 3.2.2 (version update, 2026-12-28): imports `pak` now, which
  does not exist for wasm. A third patch removes it, as for curl and gh; only
  `create_from_github()` uses it, which needs gh.
