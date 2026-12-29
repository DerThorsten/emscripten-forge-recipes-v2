# rtree

## Changes

- **rtree** (new in the old repo): the `sed` on `rtree/finder.py` is the patch
  `find-library-in-prefix.patch` now. One package for both flavors (nothing
  is compiled, it loads `libspatialindex_c.so` with ctypes), tested with
  each. New tests: an index from a generator (a callback from C++ for each
  item), an index in a file, the first import in a thread, three threads
  with an index each.
