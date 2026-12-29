# graphviz

## Changes

- **graphviz**: `python` in host of the shared build step (it compiles the
  Python binding; `python-dev` alone pins no version, so both
  `graphviz-python` builds would have been made with one Python). Cost:
  `graphviz-static` and `graphviz` are built once per Python too, although
  they do not use it.
