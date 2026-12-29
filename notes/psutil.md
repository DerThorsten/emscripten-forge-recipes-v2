# psutil

## Changes

- **psutil** build 2: `cpu_count()` in the threads flavor is
  `os.cpu_count()` (at most the pool), no longer the cores of the machine
  capped by the whole pool: 2 instead of 4 with the default pool once the
  runtime is linked with emscripten-core build 16; unchanged with an older
  runtime.
