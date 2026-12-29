# joblib

## Known issues

- Threads flavor, joblib: no threads in either flavor: on emscripten joblib reports 1 CPU and runs every job in the calling thread, also with `prefer="threads"`; `n_jobs` of scikit-learn changes nothing (open: its thread backend could work in the threads flavor)

## Changes

- **joblib, traits, future**: as the rule for every ported Python package.
  **future**: no C++ compiler (pure Python); `setuptools` in build, `python` in
  run. **traits**, **joblib**: `setuptools` in build.
