# polymake

## Changes

- **polymake** (new, 2026-12-28; the line above named it before it was
  ported): the web page's files come from a fixed commit, not from the newest
  one. polymake itself starts no threads (`--without-openmp`), in both
  flavors. Patches 0005 and 0015 include `<exception>` and `<vector>`, which
  other headers of our libc++ do not bring in.
- Pins zlib and ppl as wide as `variant.yaml` does.
