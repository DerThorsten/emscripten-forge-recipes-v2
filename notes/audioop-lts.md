# audioop-lts

## Changes

- **audioop-lts, unicodedata2, ndindex, texture2ddecoder, tinyarray,
  logbook, memory-allocator**: as the rule for every ported Python package.
  **unicodedata2**, **logbook**: the pip call is in `recipe.yaml`, `build.sh`
  deleted (it ran pip without `${PIP_ARGS}`); `python` in run.
  **tinyarray**: no `LD_LIBRARY_PATH` in front of pip. **memory-allocator**:
  `${PIP_ARGS}` instead of `--no-deps -vvv`; `ninja` in build.
  **logbook**: `python-ssl` in run (`import logbook` imports
  `logbook.handlers`, which imports `ssl`).
