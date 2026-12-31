# lpython

## Changes

- **lpython**: `-include type_traits` (`libasr/containers.h` uses
  `std::is_trivial` without the header); the cmake call passes
  `${CMAKE_ARGS}`.
- **lpython**: installs its license into `share/licenses/lpython`, so that
  packages linked with it can ship it.
