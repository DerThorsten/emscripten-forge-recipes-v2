# lfortran

## Changes

- **lfortran** (`lfortran-static`): installs its license into
  `share/licenses/lfortran-static`, so that packages linked with it can ship
  it. `lfortran` ships the licenses of the static libraries it is linked with
  (`license_file`); the staging build keeps them in the work folder for it.
