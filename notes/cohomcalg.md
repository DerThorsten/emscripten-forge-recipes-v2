# cohomcalg

## Changes

- **cohomcalg-static** 0.50 (version update, 2026-12-26): the patch
  `0001-run-traverse-worker-inline-without-threads.patch` is gone. Upstream
  changed its threading in 0.42: no thread is started unless `--threads=N`
  is given (default 1), and a thread that cannot be started is not an error
  (it goes on with those it got). Before, it started one worker per core.
  The test also runs with `--threads=2` in the threads flavor.
- **cohomcalg-static** (build 1): installs its license into
  `share/licenses/cohomcalg-static`, so that packages linked with it can ship
  it.
