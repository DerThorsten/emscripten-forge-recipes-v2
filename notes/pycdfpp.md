# pycdfpp

## Changes

- **pycdfpp** 0.21.0 (version update, 2026-12-26): the recipe had no run
  requirements; `python`, `numpy` (imported by `pycdfpp/__init__.py`; the
  test had added it by hand) and `pyyaml` are listed now, as upstream's
  metadata does. The test also writes a CDF with a variable and attributes
  to memory and reads it back (it only created an empty `CDF()`).
