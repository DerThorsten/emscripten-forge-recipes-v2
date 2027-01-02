# numpy

## Known issues

- Threads flavor, numpy: no threads of its own; correct from Python threads
- **numpy has no openblas:** `np.linalg` and `@` are slower than in the old
  channel.

- **A new minor version (2.6) needs a change in `cross-python`** in the same
  pull request: `numpy_version` and the build number (`notes/cross-python.md`).
  Until then `bottleneck`, which is built with it (`test-with`), fails.

## Changes

- **numpy** (2.5.5): built with its bundled BLAS / LAPACK in both flavors;
  openblas needs the flang compiler, which is not ported. Patch `0002`
  (flang calling convention for the LAPACK wrappers) is switched off until
  then: with the bundled LAPACK it made `np.linalg` trap ("unreachable").
  The old `threads` branch applied it to its threaded numpy all the same.
  The selector `"threads" not in c_compiler_version` is gone (the flavor is
  the compiler package here); `build.sh` uses openblas when the host env
  has it.
- **numpy** (build.sh): no `sed -i` (it differs between linux and macOS); the
  shebang hack for `cython` is removed, it was not needed.
- **numpy, pytest**: `python` in host next to `python-dev`, so the package is
  built per Python version.
- **numpy**: patch `0005` runs numpy's own thread tests in the threaded
  flavor (they were all skipped on wasm) and skips the three that need a
  subprocess.
