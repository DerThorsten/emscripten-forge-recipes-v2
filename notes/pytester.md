# pytester

## Changes

- **pytester** 1.7.0 build 1: installs the browsers with
  `python -m playwright install` instead of `playwright install`. Two
  packages install `bin/playwright` (`playwright`: a link to its node
  `cli.js`; `playwright-python`: a Python entry point). On the linux runner
  the file sometimes started the python of an earlier test env, which was
  deleted by then (`exec: .../test_scipyMm9fJH/test_build_env/bin/python3.15:
  not found`); pytester went on without a browser and the test failed with
  "playwright browser chromium is not installed" (2 of 24 test entries in
  one run).
- **pytester** 1.7.0 build 5, **pyjs_code_runner** build 4: tests of the
  threads flavor run as in a kernel (`docs/development/threads.md`).
  - A pool of 4 threads instead of 16; `pytester --pool 4 8/4` runs the tests
    with other pools / core counts too. Patch `0003` of pyjs_code_runner
    passes options of the Module through instead of asking for 16.
  - The markers `threads`, `no_threads` and `in_thread` (the test runs in a
    new Python thread) and the fixture `thread_pool` (size, reported cores,
    free threads).
  - **numexpr** (build 5, only its tests changed): one test file that says
    how many threads numexpr keeps. **rapidfuzz**, **numba**: tests written
    for the pool of 16 take the pool of 4. **numpy**'s own test suite starts
    16 threads: `--pool 16`.
