# hypothesis

## Changes

- **hypothesis** (not ported): its 6.170 releases build with maturin (Rust
  extension); left for the Rust batch.
- **hypothesis, lakers-python, pylibjpeg-rle, safetensors, tiktoken**: as
  rpds-py (`${{ compiler("c") }}`, `python` in build and host, `pip`,
  `${PIP_ARGS}`, `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR` / `PYO3_CROSS_LIB_DIR`).
