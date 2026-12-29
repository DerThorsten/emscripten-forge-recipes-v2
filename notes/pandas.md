# pandas

## Changes

- **pandas**: C compiler added (it was C++ only); no `pytz`, no `tomli`.
- **pandas** (build 1, only a test added): `test_pandas_numexpr_scipy.py`
  runs pandas with numexpr installed and `scipy.fft` in one runtime. It
  says that `import pandas` starts the threads of numexpr (one per core),
  that numexpr's threads did the arithmetic of a large frame (the size of
  the last calculation they got), and that `scipy.fft` takes one thread
  less than cores of what is left: 3 of 4 threads with 2 cores (one Python
  thread still fits), 7 of 8 with 4 cores, and with 4 threads and 4 cores
  numexpr has all 4, `scipy.fft` computes on the calling thread and a
  Python thread start raises `RuntimeError`.
