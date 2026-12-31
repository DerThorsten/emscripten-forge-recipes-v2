# octave-dynare

## Changes

- **octave-dynare**: the preprocessor is compiled with `-include iterator
  -include algorithm` (`std::inserter` in `ModFile.cc`, `std::move_iterator`
  in `EquationTags.hh`, `std::ranges::equal` in `macro/Expressions.cc`,
  used without their headers). In the threads flavor the objects it takes
  out of emscripten's libraries come from the threaded ones
  (`libc++-mt-legacyexcept.a`, `libc-mt.a`; wasm-ld: "--shared-memory is
  disallowed by cxxshim/atomic.o because it was not compiled with 'atomics'
  or 'bulk-memory' features").
- **octave-dynare**: ships the licenses of the static libraries it is linked
  with (`license_file`).
