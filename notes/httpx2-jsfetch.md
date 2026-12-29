# httpx2-jsfetch

## Changes

- **httpx2-jsfetch, huggingface_hub, tabicl**: no longer `noarch: python`
  (they need emscripten-only packages, so they are not for every platform);
  built once per Python with `cross-python`, as `ipython` is. No compiler,
  so no ABI flavor.
- **httpx2-jsfetch**: `python-ssl` in run (httpx2 imports `ssl`, which is
  not in the default python).
