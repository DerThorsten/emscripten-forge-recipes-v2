# csdp

## Changes

- **csdp** (`csdp`, `libcsdp-static`): the headers are in `include/csdp/` (were
  in `include/` itself, with names like `index.h`). The programs export `FS`,
  so that a problem can be put into their file system. The library is made
  with `emar` (patch `0002`). New tests: upstream's two tests (`theta1`,
  `g50`, both with the optimum 23) and its example for the library. CSDP's
  only threads are OpenMP, for which we have no runtime: one thread in both
  flavors.
- **csdp** (build 1): `libcsdp-static` installs its license into
  `share/licenses/libcsdp-static`, so that packages linked with it can ship it.
  `csdp` ships the licenses of the libraries it is built with (`license_file`).
