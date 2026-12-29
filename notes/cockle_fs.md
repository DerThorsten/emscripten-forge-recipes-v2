# cockle_fs

## Changes

- **cockle_fs** (build 4): a test of its own, `test_fs.js`: node loads
  `fs.js` as cockle does, checks the exported `FS`, `PATH`, `ERRNO_CODES`
  and `PROXYFS`, and writes and reads back a file. Before, only
  generic-testing ran.
