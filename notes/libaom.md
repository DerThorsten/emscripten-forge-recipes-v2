# libaom

## Changes

- **libaom**: `-DENABLE_APPS=OFF`: 3.15 builds `aomdec` / `aomenc` under
  that option, no longer under `ENABLE_EXAMPLES`, and they do not link as
  side modules (duplicate symbols). The cmake calls pass `${CMAKE_ARGS}`.
