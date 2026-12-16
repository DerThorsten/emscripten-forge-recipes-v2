# emscripten-forge recipes (v2)

Recipes for conda packages targeting `emscripten-wasm32` and `emscripten-wasm64`,
built with rattler-build. The tooling (`emforge`) lives in
`emscripten-forge-tooling-v2`; migration state lives in
`emscripten-forge-migrations-v2`.

Status: early rewrite. If something below says "planned", it does not exist yet.

## Facts

- Channel: `https://prefix.dev/emscripten-forge/7x-experimental` (may be renamed;
  it is one config value, do not hardcode it anywhere else).
- Uploads happen only from `.github/workflows/publish-packages.yaml`, via
  prefix.dev trusted publishing (no API key).

## Layout (planned)

- `recipes/recipes_native/`: packages that run on the build machine (compilers, cross tools, testers).
- `recipes/recipes_wasm/`: packages for the wasm platforms.
- Recipes can be nested at any depth, e.g. `recipes_wasm/python/python3.14/recipe.yaml`.
  A recipe is a folder with a `recipe.yaml`; its identity is the package name in
  the rendered recipe, not the folder name.
- `variant.yaml`: pins and build variants (python versions, later threads etc.).

## Rules

- Emscripten ABI: wasm packages are pinned through the `emscripten-abi` package
  (planned). Its version is the emscripten release that introduced that ABI and
  only changes on a real break. Never pin the emscripten compiler version directly.
- A package that only works on wasm is not `noarch`, even if it is pure Python.
  Build it per wasm platform. `noarch` is only for packages usable on any platform.
- Do all work through `pixi run emforge ...` (planned). Do not call
  `rattler-build` directly in CI.
- Do not edit build numbers by hand for rebuilds; migrations do that.
- Update this file in the same commit as the change it describes.

## Skills (planned)

`.claude/skills/`: `author-recipe`, `port-recipe`, `debug-build`, `run-migration`.
