# xeus-python

## Upstream

- [ ] **xeus-python**: release the GIL when back in the event loop (wasm).

## Changes

- **xeus-python** (0.19.2, build 4): built from the commit of pull request
  jupyter-xeus/xeus-python#721 (pyjs >= 7), not from a release. `python` in
  host and build, so there is one build per Python version. The static
  libraries it links are the ones of this channel's Python (system expat and
  mpdec, no sqlite / openssl / lzma). Its tests are the `test/wasm` files of
  the source, plus `xeus_test_threads.py` (Python threads in the kernel).
- **xeus-python** (threaded flavor): a pool of 4 thread workers, or as many
  as the page that loads the kernel asks for with the module option
  `pthreadPoolSize`. `build.sh` rewrites one line of `xpython.js` so the
  thread workers start from the kernel's own source: a kernel is loaded by a
  loader and does not know its URL, and this way no loader has to know about
  threads.
- **xeus-python** (build 6), patch `0001`: with threads, the kernel gives up
  the GIL when it goes back to the event loop (`pyjs_release_gil`). It kept
  it, so a thread whose work ended after the cell's code was waiting
  (`await asyncio.to_thread(...)` with a sleep, a file read or an import in
  it) never ran again. Tested as a cell (`threads_cell`). Should go into the
  xeus-python pull request, and `pyjs_release_gil` into `pyjs.h`.
