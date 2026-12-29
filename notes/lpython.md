# lpython

## Changes

- **lpython**: `-include type_traits` (`libasr/containers.h` uses
  `std::is_trivial` without the header); the cmake call passes
  `${CMAKE_ARGS}`.
