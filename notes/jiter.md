# jiter

## Changes

- **jiter**, **pydantic-core**, **orjson**, **cramjam**, **cryptography**:
  as rpds-py; `setuptools-rust` and `MATURIN_PYTHON_SYSCONFIGDATA_DIR`
  removed; `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` because pyo3 does not
  know Python 3.15 yet. **orjson**: no dependencies (`cffi`,
  `typing_extensions` removed); in the threaded flavor its
  `.cargo/config.toml` is removed, because it points cargo at the vendored
  crates only and std's own dependencies are not among them. A patch makes
  its build script ask for the target architecture: for wasm64 on Linux it
  switched on its avx512 code (x86_64 build machine, 64-bit Python) and
  did not compile; the wasm64 packages on the channel were built on a Mac.
  The build number stays: the packages do not change.
