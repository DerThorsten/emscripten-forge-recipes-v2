# uuid-utils

## Upstream

- [ ] **uuid-utils**: `mac_address` dependency on wasm64.

## Changes

- **uuid-utils, pycrdt, tokenizers, clarabel**: as rpds-py:
  `${{ compiler("c") }}` in build (emcc links the Rust objects; gives the ABI
  pin and the two flavors), `python` in build and host, `pip` in build,
  `${PIP_ARGS}`, `MATURIN_PYTHON_SYSCONFIGDATA_DIR` and `-vvv` removed,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` (Python 3.15).
