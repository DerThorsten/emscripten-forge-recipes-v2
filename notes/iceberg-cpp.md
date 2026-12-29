# iceberg-cpp

## Changes

- **iceberg-cpp**, **pytensor-base**: were in `recipes/` unchanged with no
  package on the channel, so the port run did not take their fixed versions
  from `prefixed/`; those are now the recipes (iceberg-cpp builds the vendored
  zstd library that `install` wants; pytensor-base lists `python` in build
  and run and skips Python 3.15, which pytensor 3.3 does not accept).
- **iceberg-cpp**: `ninja all libzstd_static`: the zstd it fetches is
  excluded from `all` and nothing links it in a static build, but `install`
  wants `libiceberg_vendored_zstd.a`. (Our `zstd-static` is not found
  instead: it has no `zstdConfigVersion.cmake`, and iceberg asks for a
  version.)
