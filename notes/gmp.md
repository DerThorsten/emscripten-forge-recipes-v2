# gmp

## Changes

- **gmp**: no `sed -i` (differs between Linux and macOS).
  **gmpy2**: `setuptools` in build.
- **gmp** (build 1): `gmp_sscanf` works. It stopped with "RuntimeError:
  function signature mismatch": two callbacks of the string scanner are
  called through a pointer of another type than they have (`step` is
  `void`, called as returning `void *`; `unget` is `void`, called as
  returning `int`), which wasm does not allow. A patch makes the types
  equal. New test: big number arithmetic and `gmp_sscanf`. Packages that
  link `libgmp.a` and scan strings with it only work after a rebuild (ecm
  is rebuilt; no other was looked for).
- **gmp** (`gmp-static`): installs its license into
  `share/licenses/gmp-static`, so that packages linked with it can ship it.
- License: LGPL-3.0-or-later OR GPL-2.0-or-later ("under the terms of either",
  README and every source file); the old repo said AND.
