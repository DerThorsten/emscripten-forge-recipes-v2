# tarski

## Changes

- **tarski**: `-include iterator` (`onecell/opennucad.cpp` uses
  `std::inserter` without the header).
- **tarski**: `libtarski-static` installs its license (the README) into
  `share/licenses/libtarski-static`; `tarski` ships the licenses of the static
  libraries it is linked with (`license_file`), which the staging build keeps
  in `library-licenses`.
