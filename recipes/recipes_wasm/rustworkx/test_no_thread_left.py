"""rustworkx is imported while the runtime has no thread left (a runtime of
its own: the pool is made once, at import)."""
import threading

import pytest


def distances_are_right(rustworkx):
    graph = rustworkx.generators.cycle_graph(300)
    distances = rustworkx.distance_matrix(graph, parallel_threshold=1)
    return distances[0, 150] == 150 and distances[299, 0] == 1


@pytest.mark.threads
def test_no_thread_left(thread_pool):
    stop = threading.Event()
    busy = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size)]
    for thread in busy:
        thread.start()
    try:
        import rustworkx

        # not an error: the importing thread does the work, as without threads
        assert distances_are_right(rustworkx)
    finally:
        stop.set()
        for thread in busy:
            thread.join()
    assert distances_are_right(rustworkx)
    assert thread_pool.free() == thread_pool.size
