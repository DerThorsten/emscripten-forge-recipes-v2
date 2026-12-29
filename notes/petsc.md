# petsc

## Changes

- **petsc**: `python >=3.12` in build of `petsc-static` (only a build tool
  there; `petsc-static` was built once per Python, which `emforge verify`
  refuses). The automatic port fix does not see it because the recipe also
  has `petsc4py`.
