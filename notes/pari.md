# pari

## Changes

- Installs its license into `share/licenses/pari-static` so that packages
  linked with it can ship it.
- Build 3: `--disable-mmap`, from the old repo (5789). PARI's stack allocator
  uses `mmap(MAP_FIXED|PROT_NONE)`, which fails on emscripten; with it
  passagemath-pari could not start PARI. What is already linked with
  `pari-static` keeps the old code until it is built again. `make` gets
  `AR=emar`: on macOS the Makefile's `ar` wrote an archive that
  `generic-testing` refused ("neither a WebAssembly library nor LLVM
  bitcode").
- New output `libpari`: the shared library `lib/libpari.so` (all of
  `libpari.a`, with gmp, readline and ncurses inside), the headers and
  `pari.desc`. For packages made of several modules that share PARI objects
  (passagemath-pari, see its note). Not named `pari`: recipes take the native
  `pari` of conda-forge as a build tool, and a pin of that name would apply
  to it too. Tested through passagemath-pari (`extra: test-with`).
