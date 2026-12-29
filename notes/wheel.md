# wheel

## Changes

- **wheel**: `python` in build and host, `pip` and `flit-core` in build, the
  pip call in `recipe.yaml` (`build.sh` deleted: it set `-sWASM_BIGINT` in
  `LDFLAGS`, which a pure Python package does not need, and ran pip without
  `${PIP_ARGS}`); no C compiler (pure Python); a test that writes and reads a
  wheel file.
