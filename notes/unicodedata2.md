# unicodedata2

## Changes

- **unicodedata2, logbook, memory-allocator, texture2ddecoder** (tests): do
  more than import (unicodedata2: names, lookup, normalization and its
  Unicode version; logbook: the Cython `_speedups` extension and a log record
  in a `TestHandler`; memory-allocator: the checks of the doctests in its
  compiled module `memory_allocator.test` as pytest tests; texture2ddecoder:
  BC1 blocks decoded to known BGRA pixels).
