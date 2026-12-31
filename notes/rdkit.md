# rdkit

## Changes

- **rdkit**: compiled with `-include cmath`. `nanobind/operators.h`
  (nanobind 2.10 of conda-forge) calls `std::abs` without including
  `<cmath>`, which the libc++ of emscripten 7 no longer brings in through
  other headers ("no member named 'abs' in namespace 'std'" in
  `DataStructs/nbWrap`). The same cause as shap and torchvision above;
  should go upstream to nanobind. `libfreetype.a` is no longer in the list
  of cairo's libraries: rdkit's CMake adds it itself, and a side module is
  linked with `--whole-archive` ("duplicate symbol: af_blue_stringsets" in
  `libRDKitMolDraw2D.so`).
- **rdkit**: ships the licenses of the static and header-only libraries it is
  built with (`license_file`).
