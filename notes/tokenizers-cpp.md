# tokenizers-cpp

## Changes

- **tokenizers-cpp**: `python` in build is a tool only (`python >=3.12`),
  so the library is not built once per Python.
- **tokenizers-cpp** (second, third try): the test's downloads fail loudly
  and retry (an error page saved as the model showed as "Model is not
  initialized"); its cmake call passes `${CMAKE_ARGS}` (wasm64).
- **tokenizers-cpp**: installs its license into
  `share/licenses/tokenizers-cpp-static`, so that packages linked with it can
  ship it.
