import sys
import threading

import numpy as np
import pytest

# umap is not imported at the top of this file: the first test has to be the
# first import, and it runs in a Python thread (threads flavor)


def require_global_nrt():
    import ctypes

    import numba  # noqa: F401

    # pytester's eager-preload modes load numba's runtime locally, compiled
    # code does not find it then. `import umap` already runs compiled code
    # (in pynndescent).
    try:
        getattr(ctypes.CDLL(None), "NRT_adapt_ndarray_from_python")
    except AttributeError:
        pytest.skip("pytester eagerly preloaded Numba's NRT extension locally")


def blobs(n):
    """two well separated blobs of n points"""
    rng = np.random.default_rng(0)
    return np.vstack([rng.normal(0, 1, (n, 5)), rng.normal(8, 1, (n, 5))])


def check_embedding(embedding, n):
    assert embedding.shape == (2 * n, 2)
    assert np.all(np.isfinite(embedding))
    centers = embedding[:n].mean(0), embedding[n:].mean(0)
    assert np.linalg.norm(centers[0] - centers[1]) > 1.0


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "umap" not in sys.modules
    require_global_nrt()
    import umap

    check_embedding(umap.UMAP(n_neighbors=8, n_epochs=50).fit_transform(blobs(60)), 60)


def test_fit_transform():
    require_global_nrt()
    import umap

    x = blobs(60)
    reducer = umap.UMAP(n_neighbors=8, n_epochs=50, random_state=0).fit(x)
    check_embedding(reducer.embedding_, 60)
    assert reducer.transform(x[:10] + 0.01).shape == (10, 2)


def test_approximate_neighbors():
    # from 4096 points on the neighbors come from pynndescent
    require_global_nrt()
    import umap

    reducer = umap.UMAP(n_neighbors=8, n_epochs=20, random_state=0).fit(blobs(2100))
    assert type(reducer._knn_search_index).__name__ == "NNDescent"
    check_embedding(reducer.embedding_, 2100)


@pytest.mark.threads
def test_uses_the_threads_of_numba(thread_pool):
    require_global_nrt()
    import numba
    import umap

    x = blobs(300)
    serial = umap.UMAP(n_neighbors=8, n_epochs=50, n_jobs=1).fit(x)
    parallel = umap.UMAP(n_neighbors=8, n_epochs=50).fit(x)
    assert parallel.n_jobs == -1
    check_embedding(parallel.embedding_, 300)
    # the embedding is random without a seed, the graph is not
    np.testing.assert_allclose(parallel.graph_.toarray(), serial.graph_.toarray())

    # a thread per core, started by numba, which keeps them
    assert numba.get_num_threads() == thread_pool.cores
    assert numba.threading_layer() == "workqueue"
    # and one of tqdm (umap's progress bar), which it keeps too
    others = [type(t).__name__ for t in threading.enumerate() if t is not threading.main_thread()]
    assert others == ["TMonitor"]
    assert thread_pool.free() == thread_pool.size - thread_pool.cores - 1
