# maturin

## Upstream

- [ ] **maturin**: support for `wasm64-unknown-emscripten`.
- [ ] **maturin** (since 1.17.0, PyO3/maturin#3384): in a cross build with
  `PYO3_CROSS_LIB_DIR`, the interpreter given with `-i` is checked against
  the host (`find_host_python` in `src/python_interpreter/resolver.rs`). A
  crossenv python (what pip runs in, so what the PEP 517 backend passes)
  reports the target and is refused. Our patch: `maturin/patches/0002`.

## Changes

- **maturin** 1.15.0 to 1.17.1. 1.17.0 refused the cross python that pip
  runs in ("venv/cross/bin/python is not a valid python interpreter"), so
  every wasm package built with maturin through pip failed (hypothesis,
  grobx): since PyO3/maturin#3384 the interpreter given for a cross build is
  checked against the host, and a crossenv python reports the target. New
  patch `0002` checks it against the target again, as 1.15.0 did. Patched in
  maturin, not in `cross-python`: the cross python did not change, maturin's
  own PEP 517 backend passes it, and the alternative
  (`MATURIN_PEP517_ARGS=--interpreter ...` in an activation script) is lost
  in every recipe that sets that variable (grobx).
