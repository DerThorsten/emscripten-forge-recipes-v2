# python-xxhash

## Changes

- **python-xxhash** (new): tests for threads: first import in a thread, and one
  hash object updated from three threads (it gives the GIL back while it
  hashes).
