# sparrow-ipc

## Changes

- **sparrow-ipc**: new patch `0003`: `any_output_stream.hpp` includes
  `<ios>` (`std::streamsize`; installed header as well).
  `flatbuffers 25.9.23.*` in build, the version of our `flatbuffers-static`
  (`flatc` from conda-forge is 26, and the generated headers refuse another
  version).
- **sparrow-ipc**: `sparrow-ipc-static` installs its license into
  `share/licenses/sparrow-ipc-static`; both packages ship the licenses of the
  static and header-only libraries they are built with (`license_file`).
