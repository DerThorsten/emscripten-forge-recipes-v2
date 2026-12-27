"""rayon is asked for more threads than the runtime has (a runtime of its
own: the pool is made once, at import)."""
import os

import pytest


@pytest.mark.threads
def test_more_threads_than_free(thread_pool):
    os.environ["RAYON_NUM_THREADS"] = "64"
    import rustworkx

    # not an error: the pool has the threads that could be started
    graph = rustworkx.generators.cycle_graph(300)
    distances = rustworkx.distance_matrix(graph, parallel_threshold=1)
    assert distances[0, 150] == 150 and distances[299, 0] == 1
    assert thread_pool.free() == 0
