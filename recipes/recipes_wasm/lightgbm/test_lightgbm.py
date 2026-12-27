import sys
from importlib.metadata import version

import numpy as np
import pytest

# (lightgbm is not imported here: the first test imports it in a thread)


def regression_error(**n_jobs):
    """Fits a regression with the given `n_jobs` (none: the default) and
    returns its error."""
    import lightgbm as lgb

    rng = np.random.default_rng(0)
    X = rng.random((500, 4))
    y = 3.0 * X[:, 0] + np.sin(5 * X[:, 1])

    model = lgb.LGBMRegressor(
        n_estimators=50, learning_rate=0.1, num_leaves=15, verbose=-1, **n_jobs
    )
    model.fit(X, y)
    pred = model.predict(X)

    assert pred.shape == y.shape
    return np.mean((pred - y) ** 2)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "lightgbm" not in sys.modules
    import lightgbm  # noqa: F401

    assert regression_error() < 0.1
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_lightgbm_regression():
    assert regression_error() < 0.1


def test_lightgbm_version():
    import lightgbm as lgb

    assert lgb.__version__ == version("lightgbm")


def test_serial(request):
    # (also without threads) lightgbm is built without OpenMP in either
    # flavor: it runs on the calling thread and takes none, whatever
    # `n_jobs` says. When that changes this test has to say how many threads
    # are kept.
    errors = {regression_error(**n_jobs) for n_jobs in ({}, {"n_jobs": 1}, {"n_jobs": 64})}
    assert len(errors) == 1 and errors.pop() < 0.1
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size
