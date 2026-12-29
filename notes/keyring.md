# keyring

## Changes

- **keyring, requireit, pysoundfile, zarr**: were `noarch: python` (so no
  `python_abi` pin, which generic-testing refuses); built once per Python
  with `cross-python`, as `ipython` is. **keyring**: no `entry_points` (the
  script cannot run here).
