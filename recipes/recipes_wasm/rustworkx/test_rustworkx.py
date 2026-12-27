import sys
import threading

import numpy as np
import pytest

# (rustworkx is not imported here: the first test imports it in a thread)

N = 300
# distances in a cycle of N nodes
INDEX = np.arange(N)
STEPS = np.abs(INDEX[:, None] - INDEX[None, :])
DISTANCES = np.minimum(STEPS, N - STEPS)


def parallel_functions():
    """Calls functions that run in rayon's pool and checks their results."""
    import rustworkx

    graph = rustworkx.generators.cycle_graph(N)
    # `parallel_threshold`: in parallel from this number of nodes on
    np.testing.assert_array_equal(rustworkx.distance_matrix(graph, parallel_threshold=1), DISTANCES)
    np.testing.assert_array_equal(
        rustworkx.floyd_warshall_numpy(graph, parallel_threshold=1), DISTANCES
    )
    lengths = rustworkx.all_pairs_dijkstra_path_lengths(graph, lambda _: 1.0)
    assert lengths[0][N // 2] == N // 2 and lengths[N - 1][0] == 1
    centrality = rustworkx.betweenness_centrality(graph, parallel_threshold=1)
    assert len(centrality) == N and len({round(value, 9) for value in centrality.values()}) == 1
    return True


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "rustworkx" not in sys.modules
    import rustworkx  # noqa: F401

    assert parallel_functions()
    # taken: this thread, and rayon's pool
    assert thread_pool.free() == thread_pool.size - 1 - thread_pool.cores


def test_isomorphism():
    import rustworkx

    # Adapted from tests/graph/test_isomorphic.py to work with pytest
    n = 15
    upper_bound_k = (n - 1) // 2
    for k in range(1, upper_bound_k + 1):
        for t in range(k, upper_bound_k + 1):
            result = rustworkx.is_isomorphic(
                rustworkx.generators.generalized_petersen_graph(n, k),
                rustworkx.generators.generalized_petersen_graph(n, t),
            )
            expected = (k == t) or (k == n - t) or (k * t % n == 1) or (k * t % n == n - 1)
            assert result == expected


def test_rayon_works():
    # (also without threads: there the importing thread is rayon's only
    # worker.) With threads this thread is not the one that imported
    # rustworkx: 0.18.1 build 0 waited here forever.
    assert parallel_functions()


@pytest.mark.threads
def test_pool_keeps_a_thread_per_core(thread_pool):
    # rayon's pool is started at import, with a thread per core, and kept
    assert parallel_functions()
    assert thread_pool.free() == thread_pool.size - thread_pool.cores


@pytest.mark.threads
def test_python_threads(thread_pool):
    # every free thread computes at the same time
    free = thread_pool.size - thread_pool.cores
    results = []
    all_started = threading.Barrier(free)

    def work():
        all_started.wait(120)
        results.append(parallel_functions())

    threads = [threading.Thread(target=work, daemon=True) for _ in range(free)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert results == [True] * free
    assert thread_pool.free() == free
