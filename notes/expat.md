# expat

## Changes

- **expat** 2.11.0 (version update, 2026-12-26): the three patches are now
  two. The `configure` of 2.11.0 comes from a libtool that knows emscripten,
  so most of `0001-Enable-shared-libs.patch` is gone. Two things in it are
  still wrong and stay patched: the deplibs check (without it `-lm` is
  dropped and no shared library is built at all), and the link with
  `-sSIDE_MODULE=2`, which gives a `libexpat.so` that exports nothing but
  `__wasm_call_ctors` (now `-sSIDE_MODULE=1`: the 88 `XML_*` functions).
  `generic-testing` passed that empty library, so the `libexpat` test also
  looks for `XML_ParserCreate` in the file.
- **expat** (build 2): `libexpat-dev` and `libexpat-static` install the
  license into `share/licenses/<their name>`, so that packages built with them
  can ship it.
