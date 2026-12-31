# nlohmann_json

## Changes

- **nlohmann_json, xtl, pybind11_json**: header-only, so one build for both
  ABI flavors (no threaded variant, no `emscripten-abi` pin). `nlohmann_json`
  no longer asks for `clang`. `pybind11_json` no longer builds per Python
  version; its `patches/0001-no-bitsize-check.patch` is deleted (it was not
  applied, and the file was a saved web page, not a patch).
- **nlohmann_json**: installs its license into `share/licenses/nlohmann_json`,
  so that packages built with it can ship it.
