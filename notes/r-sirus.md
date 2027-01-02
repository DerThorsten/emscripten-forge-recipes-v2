# r-sirus

## Upstream

- [ ] The package defines its own `make_unique`, which is ambiguous with
  `std::make_unique` from C++14 on (patch 0002). The package is archived at
  CRAN.

## Changes

- **r-sirus**: also built for R 4.6, which compiles packages that ask for
  C++11 as C++20; patch 0002 is for that. It changes nothing for R 4.5.
