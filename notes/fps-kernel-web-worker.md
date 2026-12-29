# fps-kernel-web-worker

## Changes

- **fps-kernel-web-worker, spatialgeometry**: were `noarch: python` (no
  `python_abi` pin, which generic-testing refuses); built once per Python
  with `cross-python`, as keyring is.
