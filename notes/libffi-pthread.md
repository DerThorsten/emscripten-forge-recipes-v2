# libffi-pthread

## Changes

- **libffi-pthread, libffi-jspi, gthread-jspi**: `skip` for the variants that
  cannot exist (the old repo's `extra: ci: platforms` is not read here, and
  it had no flavors). All three are wasm32 only (libffi 3.5.1 has no wasm64
  port; gthread-jspi asserts a 32-bit layout). **libffi-pthread** is built
  with threads only: without `-pthread` its test stops with "stackSave is
  not defined", and that failure came first, so the threads variant was
  never built. **libffi-jspi** is built without threads only (with them its
  JSPI test fails: "trying to suspend JS frames").
  **reboundx, zengl**: wasm32 only, as in the old repo (wasm64: reboundx's
  first ctypes call stops in libffi's `ffi_call_js`, zengl's JavaScript
  uses 32-bit heap offsets; both "Cannot mix BigInt and other types").
- **libffi-pthread, libffi-jspi, gthread-jspi**: the packages are named
  `libffi-pthread-static`, `libffi-jspi-static` and `gthread-jspi-static`
  (they ship static libraries). The files in them keep their names
  (`lib/libffi-jspi/libffi.a`, `libffi-jspi.pc`).
- **libffi-pthread** (`libffi-pthread-static`): its license is in
  `share/licenses/libffi-pthread-static` (it was in
  `share/licenses/libffi-pthread`), so that packages linked with it can ship
  it.
