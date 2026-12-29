# pyjs_code_runner

## Changes

- **pyjs_code_runner** (build 2): patch `0001`, the test server sends COOP /
  COEP headers; patch `0002`, it serves the `pyjs_runtime_browser.mjs` of the
  pyjs package when there is one, instead of making its own from the `.js`.
  Both should go upstream to `emscripten-forge/pyjs-code-runner`.
- **pyjs_code_runner** (build 3), patch `0003`: asks for 16 thread workers
  (numpy's thread tests start 16 threads at the same time).
