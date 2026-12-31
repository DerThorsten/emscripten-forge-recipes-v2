# flex

## Upstream

- [ ] **flex**: `INT_MAX` in `src/flexint.h` is -1 when `limits.h` is not
  included (`((int)(~0U)>>1)`). Since 2.7.27 the flex for the build machine
  then rejects every repeat count when cross-compiling ("the repeat count 1 is
  too large").

## Changes

- **flex** (2.7.27), patch `0001`: the right `INT_MAX`, see above.
- **flex** (build 1): installs its license into `share/licenses/flex-static`,
  so that packages linked with it can ship it.
