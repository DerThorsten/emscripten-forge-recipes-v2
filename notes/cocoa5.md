# cocoa5

## Upstream

- [ ] **CoCoA**: configure cannot be told what static external libraries need;
  looks for `libboost_system`, which Boost no longer has. Our patch:
  `cocoa5/patches` 0001.

## Changes

- **cocoa5**
  - Normaliz, Frobby, gfan and GSL were found, but none of them was in the
    interpreter: `normaliz-static` brings `cocoalib-static`, whose headers
    (without these libraries) came before those of the source. `$PREFIX/include`
    is `-isystem` now.
  - The `sed` edits of configure are patch `0001`; the version of Normaliz is
    asked from the library. The header of gfanlib is not changed any more.
  - Patch `0002`: the interpreter prints its prompt itself. Upstream does it in
    a thread, the only one outside the Qt GUI. Tried with threads: it never
    came, as the thread's output waits for the main thread, which reads.
  - `EXIT_RUNTIME=1`: output without a newline at the end was lost. No JSPI:
    the page's input blocks the worker. Memory starts at 128 MB (was 512).
  - New tests: the 42 tests of the interpreter that upstream has, one function
    of each library, a session that types when the prompt is there.
  - Build 1: ships the licenses of the static libraries it is linked with
    (`license_file`).
