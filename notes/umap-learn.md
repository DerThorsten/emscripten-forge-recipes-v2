# umap-learn

## Known issues

- Threads flavor, umap-learn: 0.6.1: runs on the threads of numba (above); its progress bar (tqdm, also when it is not shown) keeps one more: 3 of the 4 threads of a kernel are taken after a fit. Not run in a real kernel

## Changes

- **umap-learn** 0.6.1: needs **numba** build 4 (same pull request);
  `num_threads.patch` is gone, umap runs on the threads of numba in the
  threads flavor (old repo: one thread always). Run requirements as
  upstream; a test (there was none).
