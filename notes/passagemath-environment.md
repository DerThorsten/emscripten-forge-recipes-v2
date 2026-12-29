# passagemath-environment

## Changes

- **passagemath-environment** (with **passagemath-abi**),
  **passagemath-setup**, **passagemath-repl**: no generic-testing test. They
  stay `noarch` (python / generic): every compiled passagemath package needs
  them in its build environment, on the build machine, so they cannot be
  emscripten packages; and generic-testing refuses a `noarch: python`
  package ("depends on python but not on python_abi"). They need an entry in
  `noarch_allowed` (`emforge lint`). They are skipped in the wasm64 pass
  (`skip: host_platform == "emscripten-wasm64"`): `port try` builds a recipe
  once per wasm platform, and the second build of the same noarch file
  failed ("hash mismatch when extracting ... passagemath-abi": the package
  cache had the first one under that name).
