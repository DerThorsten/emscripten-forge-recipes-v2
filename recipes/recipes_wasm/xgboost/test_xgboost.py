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
    # this thread, and the workers of xgboost: one per core, less the caller
    assert thread_pool.free() == thread_pool.size - 1 - (thread_pool.cores - 1)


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


def test_nthread():
    # the same model for every number of threads (without threads: always one)
    import xgboost as xgb

    info = xgb.build_info()
    assert info["USE_OPENMP"] is False
    assert info["USE_THREADPOOL"] is bool(sys._emscripten_info.pthreads)
    errors = {_regression_rmse(**nthread) for nthread in ({}, {"nthread": 1}, {"nthread": 64})}
    assert len(errors) == 1 and errors.pop() < 0.1


def test_read_file(tmp_path):
    # (threads flavor) dmlc-core reads files in threads of its own
    import xgboost as xgb

    path = tmp_path / "data.libsvm"
    path.write_text("".join(f"{i % 2} 0:{i} 1:{2 * i}\n" for i in range(1000)))
    dtrain = xgb.DMatrix(f"{path}?format=libsvm")
    assert (dtrain.num_row(), dtrain.num_col()) == (1000, 2)
    np.testing.assert_array_equal(dtrain.get_label(), np.arange(1000) % 2)


@pytest.mark.threads
def test_threads_kept(thread_pool):
    # xgboost keeps a worker per core, less the caller, whatever `nthread`
    # says; the threads that read a file are given back
    assert _regression_rmse(nthread=64) < 0.1
    assert thread_pool.cores > 1
    assert thread_pool.free() == thread_pool.size - (thread_pool.cores - 1)
