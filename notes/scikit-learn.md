# scikit-learn

## Changes

- **scikit-learn**: no shebang hack on `cython`. OpenMP is still off.
- **scikit-learn** (build 1, only the test changed): the test says that
  scikit-learn is serial in both flavors and takes no thread of the pool:
  first import and fits in a Python thread; k-means, histogram gradient
  boosting and a random forest with `n_jobs` None, 2, -1 and 64. joblib
  reports 1 CPU on emscripten and runs every job in the calling thread
  (`prefer="threads"` too), so `n_jobs` changes nothing.
