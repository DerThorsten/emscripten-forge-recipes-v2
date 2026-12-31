# r-main

## Changes

- **r-main**: only the plain R front-end: no `static_libpython` variant, no
  variant key `r_main_module_static_libpython`, no dependency on the marker
  package `r-main-module-abi` (see r-reticulate above; without the key the
  old recipe does not render). `make` in build; generic-testing as a test.
  **r-main-module-abi** is not ported: nothing here needs it.
- **r-main**: ships the licenses of the static libraries it is linked with
  (`license_file`).
