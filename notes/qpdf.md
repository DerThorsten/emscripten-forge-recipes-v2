# qpdf

## Changes

- **qpdf**: installs its license into `share/licenses/qpdf-static`, so that
  packages linked with it can ship it. Its zlib and libjpeg-turbo pins are as
  wide as those in `variant.yaml` (major version).
