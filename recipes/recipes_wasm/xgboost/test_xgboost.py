import sys
from importlib.metadata import version

import numpy as np
import pytest

# (xgboost is not imported here: the first test imports it in a thread)


def _make_classification_data(n_per_class=60, n_classes=3, seed=0):
    rng = np.random.RandomState(seed)
    X, y = [], []
    for c in range(n_classes):
        X.append(rng.normal(loc=3.0 * c, scale=0.5, size=(n_per_class, 4)))
        y.append(np.full(n_per_class, c))
    return np.vstack(X), np.concatenate(y).astype(np.float32)


def _regression_rmse(**nthread):
    """Trains a regression with the given `nthread` (none: the default) and
    returns its error."""
    import xgboost as xgb

    rng = np.random.RandomState(1)
    X = rng.uniform(-1.0, 1.0, size=(200, 3))
    y = 2.0 * X[:, 0] - X[:, 1] + 0.5 * X[:, 2]
    dtrain = xgb.DMatrix(X, label=y, **nthread)
    params = {"objective": "reg:squarederror", "eta": 0.3, "max_depth": 4, **nthread}
    bst = xgb.train(params, dtrain, num_boost_round=50)
    pred = bst.predict(dtrain)
    return np.sqrt(np.mean((pred - y) ** 2))


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "xgboost" not in sys.modules
    import xgboost  # noqa: F401

    assert _regression_rmse() < 0.1
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_import_version():
    import xgboost as xgb

    assert isinstance(xgb.__version__, str)
    assert xgb.__version__ == version("xgboost")


def test_compat_lazy_isinstance():
    from xgboost.compat import lazy_isinstance

    a = np.array([1, 2, 3])
    assert lazy_isinstance(a, "numpy", "ndarray")
    assert not lazy_isinstance(a, "numpy", "dataframe")


def test_multiclass_classification():
    import xgboost as xgb

    X, y = _make_classification_data()
    dtrain = xgb.DMatrix(X, label=y)
    params = {
        "objective": "multi:softmax",
        "num_class": 3,
        "eta": 0.3,
        "max_depth": 3,
        "nthread": 1,
    }
    bst = xgb.train(params, dtrain, num_boost_round=10)
    pred = bst.predict(dtrain)
    error_rate = np.sum(pred != y) / y.shape[0]
    assert error_rate < 0.05


def test_multiclass_probabilities():
    import xgboost as xgb

    X, y = _make_classification_data()
    dtrain = xgb.DMatrix(X, label=y)
    params = {
        "objective": "multi:softprob",
        "num_class": 3,
        "eta": 0.3,
        "max_depth": 3,
        "nthread": 1,
    }
    bst = xgb.train(params, dtrain, num_boost_round=10)
    probs = bst.predict(dtrain).reshape(y.shape[0], 3)
    np.testing.assert_allclose(probs.sum(axis=1), 1.0, rtol=1e-5)
    assert np.mean(np.argmax(probs, axis=1) == y) > 0.95


def test_regression():
    assert _regression_rmse(nthread=1) < 0.1


def test_model_roundtrip():
    import xgboost as xgb

    X, y = _make_classification_data()
    dtrain = xgb.DMatrix(X, label=y)
    params = {"objective": "multi:softmax", "num_class": 3, "nthread": 1}
    bst = xgb.train(params, dtrain, num_boost_round=5)
    raw = bst.save_raw("json")

    loaded = xgb.Booster()
    loaded.load_model(bytearray(raw))
    np.testing.assert_array_equal(bst.predict(dtrain), loaded.predict(dtrain))


def test_serial(request):
    # (also without threads) xgboost is built without OpenMP in either
    # flavor: it runs on the calling thread and takes none, whatever
    # `nthread` says. When that changes this test has to say how many
    # threads are kept.
    import xgboost as xgb

    assert xgb.build_info()["USE_OPENMP"] is False
    errors = {_regression_rmse(**nthread) for nthread in ({}, {"nthread": 1}, {"nthread": 64})}
    assert len(errors) == 1 and errors.pop() < 0.1
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size
