# grobx

## Changes

- **grobx** (new in the old repo, 9333): as the Rust packages above
  (`${{ compiler("c") }}`, no `MATURIN_PYTHON_SYSCONFIGDATA_DIR`). Both
  flavors are built without the engine's `threads` feature, as in the old
  repo. **grobx-sage** was `noarch: python`: it needs grobx and passagemath,
  which only exist for wasm, so it is built once per Python with
  `cross-python`, as keyring is; generic-testing runs without the
  `target_platform` override.
