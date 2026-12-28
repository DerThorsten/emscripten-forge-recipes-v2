"""xgboost when the runtime has no thread left at the first training. A
runtime of its own: xgboost keeps the threads it once got."""
import threading

import numpy as np
import pytest


def train(**nthread):
    import xgboost as xgb

    x = np.random.default_rng(0).random((500, 4))
    dtrain = xgb.DMatrix(x, label=x[:, 0] - x[:, 1], **nthread)
    return xgb.train({"max_depth": 4, **nthread}, dtrain, num_boost_round=10).predict(dtrain)


@pytest.mark.threads
def test_no_thread_left(thread_pool):
    serial = train(nthread=1)
    assert thread_pool.free() == thread_pool.size

    stop = threading.Event()
    busy = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size)]
    for thread in busy:
        thread.start()
    try:
        # the caller does all the work
        np.testing.assert_array_equal(train(), serial)
    finally:
        stop.set()
        for thread in busy:
            thread.join()

    # threads are free again: now it takes them
    np.testing.assert_array_equal(train(), serial)
    assert thread_pool.free() == thread_pool.size - (thread_pool.cores - 1)
