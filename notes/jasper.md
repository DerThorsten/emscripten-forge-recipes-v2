# jasper

## Changes

- **jasper** 4.3.0: no CPS file (`JAS_ENABLE_CMAKE_PACKAGE_CONFIG_CPS=OFF`,
  as in the old repo). cmake prefers it to the cmake config, and it asks for
  a config file of `JPEG`, which our jpeg package does not have.
