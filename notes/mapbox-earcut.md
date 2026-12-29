# mapbox-earcut

## Changes

- **mapbox-earcut** (new in the old repo): built as soxr-python is
  (`${PYTHON}`, FindPython pointed at the target Python); no upper limit on
  nanobind. No thread code. New tests: a circle with a hole (area and number
  of triangles), all four number types, the first import in a thread.
