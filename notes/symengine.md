# symengine

## Upstream

- [ ] **symengine**: in xeus-cpp an expression in the same cell as the include
  fails ("undefined symbol '_ZN9SymEngine3oneE'"): the header loads the
  library while the cell runs, but its inline functions need data of it. And
  the include of CppInterOp uses the deprecated path. Our patches (from the
  old repo): `symengine/patches/wasm-expression.patch`, `cppinterop-2.patch`.

## Changes

- **symengine** 0.16.1 together with **python-symengine** 0.16.0 (version
  update, 2026-12-26): symengine.py 0.16.0 asks cmake for SymEngine 0.16.0
  or newer ("Could not find a configuration file for package SymEngine that
  is compatible with requested version 0.16.0", found 0.15.0), so the
  library is updated in the same pull request; python-symengine's pins are
  `symengine-dev` / `symengine` `>=0.16.0,<0.17`.
  Build 1: the two xeus-cpp patches of the old repo (9400).
  `WITH_SYMENGINE_THREAD_SAFE` (atomic reference counts) follows the flavor;
  python-symengine is rebuilt, since the counting is inline in the headers.
  The kernel test reports through stderr instead of `assert`, and uses one
  expression from two threads in the threads flavor.
- **symengine**: `symengine-dev` installs its license into
  `share/licenses/symengine-dev`; `symengine` ships the licenses of the
  libraries it is built with (`license_file`), which the staging build keeps
  in `library-licenses`.
