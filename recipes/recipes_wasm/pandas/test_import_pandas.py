import io
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (pandas is not imported here: the first test imports it in a thread)


@pytest.fixture
def pd():
    import pandas

    return pandas


def known_results(pd):
    frame = pd.DataFrame({"key": list("abacba"), "value": [1, 2, 3, 4, 5, 6]})
    assert frame.groupby("key")["value"].sum().to_dict() == {"a": 10, "b": 7, "c": 4}
    assert frame.sort_values("value", ascending=False)["key"].tolist() == list("abcaba")
    other = pd.DataFrame({"key": ["a", "b"], "factor": [10, 100]})
    assert frame.merge(other, on="key").eval("value * factor").sum() == 800
    table = pd.read_csv(io.StringIO("x,y,name\n1,2.5,one\n3,4.5,three\n"))
    assert table["y"].sum() == 7.0
    assert table["name"].str.upper().tolist() == ["ONE", "THREE"]
    days = pd.Series(range(60), index=pd.date_range("2024-01-01", periods=60, freq="D"))
    assert days.resample("MS").sum().tolist() == [465, 1305]
    assert pd.Series([1, 2, 3, 4]).rolling(2).mean().tolist()[1:] == [1.5, 2.5, 3.5]
    assert pd.to_datetime("2024-02-29").day_name() == "Thursday"


def work(pd, seed):
    """group, merge, sort and a csv round trip of one frame"""
    import numpy as np

    rng = np.random.default_rng(seed)
    frame = pd.DataFrame({"key": rng.integers(0, 50, 20_000), "value": rng.standard_normal(20_000)})
    grouped = frame.groupby("key")["value"].agg(["sum", "mean", "count"])
    merged = frame.merge(grouped, left_on="key", right_index=True)
    back = pd.read_csv(io.StringIO(frame.head(2_000).to_csv(index=False)))
    return (
        round(float(grouped["sum"].sum()), 6),
        int(merged["count"].sum()),
        round(float(back["value"].sum()), 6),
        frame.sort_values("value")["key"].iloc[:10].tolist(),
    )


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "pandas" not in sys.modules
    import pandas

    known_results(pandas)


def test_known_results(pd):
    known_results(pd)


def test_pandas_series(pd):
    import numpy as np

    assert len(pd.Series()) == 0
    series = pd.Series(np.array(["e", "m", "f", "o", "r", "g", "e"]))
    assert series.value_counts()["e"] == 2
    assert "".join(series) == "emforge"


def test_pandas_dataframe(pd):
    assert pd.DataFrame().empty
    frame = pd.DataFrame(["emscripten", "forge", "packages", "python"])
    assert frame.shape == (4, 1)
    assert frame[0].str.len().tolist() == [10, 5, 8, 6]


@pytest.mark.threads
def test_two_threads_at_the_same_time(pd):
    seeds = list(range(8))
    expected = [work(pd, seed) for seed in seeds]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda seed: work(pd, seed), seeds)) == expected


@pytest.mark.threads
def test_keeps_no_thread(pd, thread_pool):
    # pandas has no threads of its own (numexpr, which it uses when it is
    # installed, has: see its recipe)
    work(pd, 0)
    assert thread_pool.free() == thread_pool.size
