# clangd

## Changes

- **clangd**: only built in the threads flavor (`skip` for
  `c_compiler != "emscripten-mt"`). It is linked with `-sPROXY_TO_PTHREAD`;
  the compiler of the other flavor removes `-pthread`
  (`EM_FORGE_REMOVE_FLAGS`), so cmake's first link test failed ("em++:
  error: -sPROXY_TO_PTHREAD requires -pthread to work!", shown by cmake as
  "libstdc++ version must be at least 7.4") and nothing was ever built.
