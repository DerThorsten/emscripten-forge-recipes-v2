# bcrypt

## Changes

- **bcrypt, rustworkx**: as rpds-py and tiktoken (`${{ compiler("c") }}`,
  `python` in build and host, `setuptools`,
  `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`, no
  `MATURIN_PYTHON_SYSCONFIGDATA_DIR`); bcrypt's module had no
  `PyInit__bcrypt`. **rustworkx**: `numpy` in host.
