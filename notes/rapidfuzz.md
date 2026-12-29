# rapidfuzz

## Changes

- **rapidfuzz**: `CMAKE_ARGS` was set but not exported, so the toolchain
  flags never reached scikit-build-core; on macOS it then passed `-arch`.
  **rapidfuzz**, **soxr-python**: the `cmake --version` warm-up.
  **rapidfuzz** 3.14.7 -> 4.0.0 (old repo, `emforge port update`): the
  build requirements are those of its `pyproject.toml`
  (`scikit-build-core >=0.11`, `hatch-fancy-pypi-readme`,
  `cython >=3.1.6,<3.4.0`; the old repo dropped cython, we had no bounds).
  4.0.0 has a thread pool of its own in place of taskflow; it takes the
  threads it gets and never more workers than cores. The test now checks
  that the compiled extension is used (the build can fall back to pure
  Python) and runs `process.cdist` with more workers than free threads.
