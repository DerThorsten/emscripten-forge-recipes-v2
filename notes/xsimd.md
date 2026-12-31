# xsimd

## Changes

- **xsimd, cli11**: header-only, so one build for both ABI flavors (no
  threaded variant, no `emscripten-abi` pin), as nlohmann_json. **xsimd**:
  no longer builds its test suite into the package (`bin/test_xsimd.js`,
  `.wasm`, an HTML page and a playwright script were shipped in `bin/`);
  the `-DEMSCRIPTEN` workaround for those tests is gone. Both have a test
  that compiles a small program against the headers and runs it in node.
  **cli11**: no C compiler. Both install with `ninja -C build install`
  (`cmake --install` fails: the compiler package's `cmake` wrapper adds
  `-DCMAKE_TOOLCHAIN_FILE`, which `--install` refuses).
- **xsimd**: installs its license into `share/licenses/xsimd`, so that
  packages built with it can ship it.
