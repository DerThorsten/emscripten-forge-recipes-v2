# FAQ

This section is relatively empty. Contributions are welcome via pull request.

## What is the difference between emscripten-forge and Pyodide?

[Pyodide](https://pyodide.org/en/stable/) is a full Python distribution for WebAssembly running in the browser and Node.js. Its packages are either Python packages or shared libraries needed by those Python packages, and it lives in the `pip` ecosystem.

Emscripten-forge is a conda channel that provides packages for the `emscripten-wasm32` and `emscripten-wasm64` platforms. There is substantial overlap in Python packages, but emscripten-forge also ships non-Python packages (R, Octave, C/C++ libraries, Jupyter kernels, and more) and lives in the `conda` / `mamba` / `rattler` / `pixi` ecosystem.

## What is the difference between the 4x, 6x and 7x channels?

A channel is named after the emscripten version its packages are built with. Packages of different channels cannot be mixed.

[`emscripten-forge/7x-experimental`](https://prefix.dev/channels/@emscripten-forge/7x-experimental) is what this documentation describes and where new development happens. It is built with Emscripten 7.0 for `emscripten-wasm32` and `emscripten-wasm64`, and every package with compiled code exists with and without threads. It is still in development.

[`emscripten-forge/6x`](https://prefix.dev/channels/@emscripten-forge/6x) is the generation before: Emscripten 6.0, both platforms.

[`emscripten-forge/4x`](https://prefix.dev/channels/@emscripten-forge/4x) is older: Emscripten 4.0, `emscripten-wasm32` only. See the [6x and wasm64 blog post](../blog/posts/wasm64.md) and the [migration guide](../development/migrating_4x_to_6x.md).
