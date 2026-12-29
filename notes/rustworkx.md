# rustworkx

## Known issues

- Threads flavor, rustworkx: build 1: rayon's pool has one thread per reported core (or `RAYON_NUM_THREADS`), started at import and kept (`import rustworkx` takes 2 of the 4 threads of a kernel); fewer when fewer are free. Open: imported while no thread is free, the importing thread is the only worker, and a parallel function called from another thread later waits forever (as build 0 always did). Not run in a real kernel

## Changes

- **rustworkx** (build 1): on emscripten upstream makes the thread that
  imports rustworkx the only worker of rayon's pool (`num_threads(1)
  .use_current_thread()`, written for Pyodide, which has no threads). In
  the threads flavor a parallel function (`distance_matrix`,
  `floyd_warshall_numpy`, `all_pairs_dijkstra_*`, `betweenness_centrality`,
  ...) called from any other Python thread then waited for that worker
  forever, with the GIL held: the whole runtime stopped (seen: import on
  the main thread, call in a `threading.Thread`). Patch
  `0001-rayon-pool-of-the-threads-that-start.patch` (`src/lib.rs`): at
  import it counts how many threads can be started, up to rayon's own
  default (one per reported core, or `RAYON_NUM_THREADS`), and makes the
  global pool with that many; only with none (no thread left, or the
  flavor without threads) it is the importing thread as before. rayon
  itself fails for good when one of its threads does not start, hence the
  count first. Tests: `thread_pool` (also 8 threads and 4 cores), first
  import in a thread, calls from the main thread and from Python threads;
  two more files, each in a runtime of its own, for `RAYON_NUM_THREADS=64`
  and for an import with no thread left. Measured: 2 threads kept from
  import on with 4 / 2, 4 with 8 / 4. Also `python` in build: the Python
  3.15 build stopped at "Version mismatch: host=3.15, build=3.14".
