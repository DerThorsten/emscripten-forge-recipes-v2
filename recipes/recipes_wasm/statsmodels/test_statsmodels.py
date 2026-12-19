def test_import_statsmodels():
    import statsmodels


def test_ols():
    import numpy as np
    import statsmodels.api as sm

    rng = np.random.default_rng(0)
    x = rng.normal(size=100)
    y = 2.0 * x + 1.0 + rng.normal(scale=0.1, size=100)
    res = sm.OLS(y, sm.add_constant(x)).fit()
    assert abs(res.params[0] - 1.0) < 0.1
    assert abs(res.params[1] - 2.0) < 0.1


def test_arima():
    # the state space models use the compiled (Cython) Kalman filter
    import numpy as np
    import pandas as pd
    from statsmodels.tsa.arima.model import ARIMA

    rng = np.random.default_rng(0)
    y = pd.Series(np.cumsum(rng.normal(size=60)))
    res = ARIMA(y, order=(1, 0, 0)).fit()
    assert res.forecast(3).shape == (3,)
