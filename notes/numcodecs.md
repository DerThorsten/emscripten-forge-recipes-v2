# numcodecs

## Known issues

- Threads flavor, numcodecs: build 1: Blosc keeps one thread per reported core (at most 8) from its first larger call on the main thread (2 of the 4 threads of a kernel), until `numcodecs.blosc.set_nthreads(1)`; in other Python threads it takes none. It takes what it gets. The other codecs have no threads. Not run in a real kernel

## Changes

- **numcodecs**: `python-lzma` in run (`numcodecs.lzma` needs the stdlib
  `lzma`, an opt-in package).
- **numcodecs** (build 1): Blosc (the vendored c-blosc) in the threads
  flavor has a pool of its own, a thread per reported core by numcodecs'
  default, used on the main thread and kept. When a thread did not start
  (`blosc.set_nthreads` above what the runtime has free, or the default
  next to another library's threads) the call failed with `RuntimeError:
  error during blosc compression: -1`, and the threads that had started
  were never given back: nothing could start a thread afterwards. Patch
  `0002-blosc-takes-the-threads-it-gets.patch`: the threads are created
  before the barriers that count them, c-blosc goes on with the ones that
  started and remembers that number (`blosc.get_nthreads()` says it); with
  fewer than two the calling thread does the work. The same in the flavor
  without threads, where a number above 1 was an error. The test file now
  has thread tests (`thread_pool`, also with 8 threads and 4 cores).
  Measured: 2 threads kept with 4 / 2, 4 with 8 / 4, none after
  `set_nthreads(1)`; none in a Python thread that is not the main one.
