import sys
import threading

import numpy as np
import pytest
import pyjs


def data():
    rng = np.random.RandomState(0)
    X = rng.rand(5000, 20)
    return X, (X[:, 0] + X[:, 1] > 1).astype(int)


def fit_everything(n_jobs=None):
    """the estimators that use threads elsewhere: OpenMP (k-means, histogram
    gradient boosting) and joblib (random forest)"""
    from sklearn.cluster import KMeans
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier

    X, y = data()
    assert KMeans(n_clusters=5, n_init=2, random_state=0).fit(X).inertia_ > 0
    assert HistGradientBoostingClassifier(max_iter=10).fit(X, y).score(X, y) > 0.9
    assert RandomForestClassifier(n_estimators=16, n_jobs=n_jobs, random_state=0).fit(X, y).score(X, y) > 0.9


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "sklearn" not in sys.modules
    import sklearn  # noqa: F401

    fit_everything()
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_serial(request):
    # (also without threads) scikit-learn has no threads here, in either
    # flavor: OpenMP is patched out, and joblib runs every job in the calling
    # thread on emscripten, whatever n_jobs says. Not an error, and nothing
    # is taken from the pool. When that changes this test has to say how
    # many threads are kept.
    import joblib
    import threadpoolctl

    assert joblib.cpu_count() == 1
    assert threadpoolctl.threadpool_info() == []
    for n_jobs in (None, 2, -1, 64):
        fit_everything(n_jobs)
        workers = joblib.Parallel(n_jobs=n_jobs, prefer="threads")(
            joblib.delayed(threading.get_ident)() for _ in range(20)
        )
        assert set(workers) == {threading.get_ident()}
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size


def  test_numpy_testing():
    import numpy.testing as npt


def test_scikit_learn():
    print("1.1")
    import numpy as np
    import sklearn
    from sklearn.linear_model import LogisticRegression
    print("1.2")
    rng = np.random.RandomState(42)
    X = rng.rand(100, 20)
    y = rng.randint(5, size=100)
    print("1.3")
    estimator = LogisticRegression(solver='newton-cholesky')
    print("1.4")
    estimator.fit(X, y)
    print(estimator.predict(X))
    estimator.score(X, y)
    print("1.5")

def test_logistic_regression():
    print("2.1")
    from sklearn.datasets import load_iris
    print("2.2")
    from sklearn.linear_model import LogisticRegression
    print("2.3")
    X, y = load_iris(return_X_y=True)
    print("2.4")
    clf = LogisticRegression(random_state=0, max_iter=1000).fit(X, y)
    print(clf.predict(X[:2, :]))
    print("2.5")
    print(clf.predict_proba(X[:2, :]))
    print("2.6")
    print(clf.score(X, y))



# skip_non_worker = pytest.mark.skipif(
#     not is_browser_worker,
#     reason="requires browser-worker, not node",
# )

# FIXME: downloading does not work, it is an issue from pyjs.
# Uncaught (in promise) TypeError: can't access property "buffer", handle is undefined
#    __emval_get_property http://localhost:9007/xeus/.../bin/xpython.js
@pytest.mark.skip(reason="dataset download returns an empty file in the browser backends (see FIXME above)")
def test_dl():
    from sklearn import datasets
    iris = datasets.fetch_california_housing()