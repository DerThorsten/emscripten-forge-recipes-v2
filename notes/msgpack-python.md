# msgpack-python

## Changes

- **msgpack-python**: build 1 has the C extension (`msgpack._cmsgpack`).
  Build 0 set `MSGPACK_PUREPYTHON=1` and was the pure Python fallback in
  every variant, although built per flavor with the compiler. The recipe
  runs cython itself (the git archive has no generated `.c` file); the test
  asserts the extension is the one in use (was: import only).
