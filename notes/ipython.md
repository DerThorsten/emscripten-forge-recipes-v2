# ipython

## Changes

- **ipython** (9.19.1): pure Python, so no compiler and no ABI flavor. Run
  dependencies as in its `pyproject.toml` (`jedi` and
  `ipython_pygments_lexers` were missing, `backcall`, `pickleshare`,
  `pexpect` and `typing_extensions` are not needed). The patch for asyncio
  used `traceback` without importing it.
