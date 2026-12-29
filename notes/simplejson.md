# simplejson

## Changes

- **simplejson**: build 1 no longer depends on `numpy`. The recipe had
  `numpy` in host (and `cython`, `extension-helpers` in build), none of
  which simplejson uses; numpy's run export made every install of
  simplejson pull numpy. `python` at run time; the C compiler instead of
  the C++ one; `REQUIRE_SPEEDUPS=1`, so a C extension that cannot be built
  is an error (it was built before, too).
