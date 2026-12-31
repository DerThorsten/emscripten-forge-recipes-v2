# libffi

## Known issues

- **A variadic call through ctypes can pass a wrong `int`** (gone with
  libffi 3.8.3: cffi has it since its build 1, ctypes gets it when `python`
  is built again): a 32-bit variadic argument that is the last one
  and directly follows a 64-bit one arrives as garbage. `printf("%.1f %d")`
  on both platforms; on wasm64 also `"%s %d"` and `"%ld %d"` (pointers and
  `long` are 64-bit there). Fine: `"%d %s"`, `"%s %s"`, `"%s %ld"`,
  `"%d %d %d"`, `"%s %d %d"`. Both flavors. Calls that are not variadic are
  fine. cffi's recipe tests it.

## Changes

- **libffi** (build 2): patch `0001`. Its JS helper `unbox_small_structs` was
  an EM_JS function that two other EM_JS functions called by name, which only
  exists in a static link: the first ctypes call in `libpythonX.Y.so` failed
  with "unbox_small_structs is not defined". It is a macro with a JS function
  expression now, part of both callers. To be sent upstream.
- **libffi** (`libffi-static`) 3.8.3 (version update, 2026-12-26): patch
  `0001` made again and renamed
  (`0001-wasm-EM_JS-functions-work-in-a-side-module.patch`). 3.8.3 has a
  second JS helper that EM_JS functions call by name (`vararg_slot_info`):
  a macro now, like `unbox_small_structs`. New in 3.8.3: closures are wasm
  trampolines, and their JS (four functions and a cache) stands after the
  body of the EM_JS function `ffi_prep_closure_loc_js`. The dynamic linker
  evaluates an EM_JS function of a side module as `(args) => BODY`, so that
  cannot be loaded; the functions are inside the body now and the cache of
  compiled trampoline modules is a property of the function table. New test
  `link_test/`: a call with structs, a variadic call and two closures, in
  node, linked statically and as a side module loaded with `dlopen`.
  Nothing uses the new library before `python` is built again.
  Build 1: `libffi.pc` is in the package (it was deleted, its paths were
  those of a staging folder). Installed into the prefix directly, so conda's
  prefix replacement does what the old repo does with `sed`. The link test
  uses it.
  **cffi** (build 1) finds libffi with it and links it. Before, its library
  was the literal text `$PREFIX/lib/libffi.a`; the package imports `ffi_call`
  and used the older libffi inside `libpythonX.Y.so`. That one passes a wrong
  `int` in some variadic calls; with 3.8.3 the test for it passes, so its
  `xfail` is gone. `-mno-extended-const` as for `libpythonX.Y.so`.
- **libffi** (`libffi-static`): installs its license into
  `share/licenses/libffi-static`, so that packages linked with it can ship it.
