# jasper

## Changes

- **jasper** 4.3.0: no CPS file (`JAS_ENABLE_CMAKE_PACKAGE_CONFIG_CPS=OFF`,
  as in the old repo). cmake prefers it to the cmake config, and it asks for
  a config file of `JPEG`, which our jpeg package does not have.
- **jasper** (`jasper-static`): installs its license into
  `share/licenses/jasper-static`, so that packages linked with it can ship it.
