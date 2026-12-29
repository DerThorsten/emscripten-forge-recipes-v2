# r-wasm-tester

## Changes

- **r-wasm-tester** (build 2): runs R built with threads. A thread's worker
  is started from the tester's file; there it now loads only R's JavaScript
  and how to find R's libraries.
- **r-wasm-tester** (0.7.0): `RTESTER_MOUNT_PYTHON=1` copies
  `lib/pythonX.Y` and `lib/libpythonX.Y.so` into the virtual `/lib`
  (reticulate); `RTESTER_NO_HOST_COMMANDS=1` empties node's `PATH`, so
  `system()` finds no program of the build machine, as in a browser.
