# cairo

## Changes

- **cairo**: `libcairo-static` installs its licenses into
  `share/licenses/libcairo-static`, so that packages linked with it can ship
  them. Its pins of fontconfig, pixman, zlib and libffi are as wide as those
  in `variant.yaml`.
- Built without lzo (GPL). Only `libcairo-script-interpreter.a` used it, for
  scripts compressed with lzo (zlib ones still work), and no recipe links
  that library. `libcairo.a` never contained it, so pycairo, rdkit and r-main
  have no GPL code from cairo, also not in builds made before.
