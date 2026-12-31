# graphviz

## Changes

- **graphviz**: `python` in host of the shared build step (it compiles the
  Python binding; `python-dev` alone pins no version, so both
  `graphviz-python` builds would have been made with one Python). Cost:
  `graphviz-static` and `graphviz` are built once per Python too, although
  they do not use it.
- **graphviz** (`graphviz-static`): installs its license into
  `share/licenses/graphviz-static`, so that packages linked with it can ship
  it. All outputs ship the licenses of the static libraries they are linked
  with (`license_file`); the staging build keeps them in the work folder for
  `graphviz` and `graphviz-python`. `zlib-static` and `libwebp-static` may be any
  1.x at runtime, as their pins.
