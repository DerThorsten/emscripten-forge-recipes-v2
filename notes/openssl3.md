# openssl3

## Changes

- **openssl3**: `no-threads` was hardcoded; it now follows the flavor.
- Installs its license into `share/licenses/libopenssl-static` so that
  packages linked with it can ship it.
