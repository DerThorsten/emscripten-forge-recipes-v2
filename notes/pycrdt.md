# pycrdt

## Known issues

- **Users of anyio** (pycrdt) need `python-ssl` in run.

## Changes

- **pycrdt**: `cffi` and `setuptools-rust` removed (not used: a maturin /
  pyo3 package); `python` in run; `python-ssl` in run: pycrdt needs anyio,
  whose asyncio backend imports `ssl`, and `_ssl` is a package of its own
  here (`Doc()` failed with "No module named '_ssl'"). Build number 1 (local
  rebuild after the failed test; never uploaded as 0).
