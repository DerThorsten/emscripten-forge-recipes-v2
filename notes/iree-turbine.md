# iree-turbine

## Changes

- **iree-turbine**: no longer `noarch: python` (it needs emscripten-only
  packages); built once per Python with `cross-python`. No
  `iree-boo-driver` command (a console script cannot run here). The test that
  uses `torch.compile` is skipped on Python 3.15 (see pytorch).
