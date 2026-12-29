# contourpy

## Changes

- **contourpy**, **matplotlib**, **scikit-image**: `pybind11` from the build
  environment, as scipy. matplotlib links the system freetype, qhull,
  harfbuzz, libraqm and sheenbidi. scikit-image: run dependencies as
  upstream requires them (`tifffile` in; `matplotlib-base`, `pywavelets`,
  `pooch` out); no `sed -i` and no hand-set link flags in `build.sh`.
