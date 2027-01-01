# flex

## Upstream

- [ ] **flex**: `INT_MAX` in `src/flexint.h` is -1 when `limits.h` is not
  included (`((int)(~0U)>>1)`). Since 2.7.27 the flex for the build machine
  then rejects every repeat count when cross-compiling ("the repeat count 1 is
  too large").

- [ ] **flex**: since 2.7.31 `src/misc.c` uses `UCHAR_MAX`, which is
  undeclared in the same build (no `limits.h`, no fallback in `flexint.h`).

## Changes

- **flex** (2.7.31), patch `0001`: also defines `UCHAR_MAX` when it is
  missing; the flex for the build machine did not compile.

- **flex** (2.7.27), patch `0001`: the right `INT_MAX`, see above.
- **flex** (build 1): installs its license into `share/licenses/flex-static`,
  so that packages linked with it can ship it.
