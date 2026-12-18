# Installing packages

Emscripten-forge packages are hosted on [prefix.dev](https://prefix.dev/groups/emscripten-forge).

## Channels

- `emscripten-forge/6x`: the current channel, built with emscripten 6.
- `emscripten-forge/7x-experimental`: the next generation, built with emscripten 7. Still in development: packages are replaced and deleted without notice, and only part of the packages is there yet.
- `emscripten-forge/4x`: the previous generation.

Never mix two of these channels in one environment.

## Install packages with micromamba

[micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html#micromamba-installation) is recommended for installing packages from emscripten-forge.

Add the desired emscripten-forge channel to a conda configuration file, or pass it with `--channel` / `-c` when installing packages, e.g.:

```bash
micromamba create -n myenv \
    --platform=emscripten-wasm32 \
    -c https://prefix.dev/emscripten-forge/6x \
    -c conda-forge \
    --yes \
    python numpy scipy matplotlib
```

Use `--platform=emscripten-wasm64` for a wasm64 environment.

Noarch packages come from conda-forge. Packages compiled for `emscripten-wasm32` or `emscripten-wasm64` come from emscripten-forge.

## Threads (7x only)

On `7x-experimental` every package with compiled code exists with and without threads. Without asking you get the packages without threads. For the threaded ones, add `emscripten-abi=*=pthreads_*`:

```bash
micromamba create -n myenv \
    --platform=emscripten-wasm32 \
    -c https://prefix.dev/emscripten-forge/7x-experimental \
    -c conda-forge \
    --yes \
    python numpy "emscripten-abi=*=pthreads_*"
```

A page that loads threaded packages must be cross-origin isolated. See {doc}`../development/threads`.
