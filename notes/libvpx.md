# libvpx

## Known issues

- Threads flavor, libvpx: no threads unless the caller asks (`g_threads`, `threads`); an error, no abort, when one cannot start. Not run in a real kernel

## Changes

- **libvpx** (new in the old repo): with threads in the threads flavor
  (`--enable-multithread`; the old repo turned them off everywhere). The
  caller asks for them (`g_threads`, `threads`; default: none), and libvpx
  itself returns an error when one cannot start. The test encodes and
  decodes with VP8 and VP9 and compares the pictures; with threads also that
  they are started, that VP9 gives the same bytes as without, and that an
  empty pool is an error, not a hang.
- **libvpx**: installs its license into `share/licenses/libvpx-static`, so
  that packages linked with it can ship it.
