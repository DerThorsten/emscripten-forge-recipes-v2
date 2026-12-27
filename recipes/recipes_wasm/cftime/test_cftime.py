import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# cftime is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Dates to numbers and back in several calendars; returns plain data."""
    import cftime

    units = "days since 2000-01-01 00:00:00"
    out = []
    for calendar in ("standard", "noleap", "360_day", "julian"):
        numbers = [i * 36.5 for i in range(n)]
        dates = cftime.num2date(numbers, units, calendar=calendar)
        back = cftime.date2num(dates, units, calendar=calendar)
        last = dates[-1]
        out.append(
            (
                calendar,
                last.isoformat(),
                last.dayofyr,
                max(abs(float(a) - b) for a, b in zip(back, numbers)) < 1e-6,
            )
        )
    return out


def known_results():
    import datetime

    import cftime

    # cftime has no Python fallback: all of it is the Cython extension
    assert cftime.datetime.__module__ == "cftime._cftime"

    # 3650 days after 2000-01-01
    assert work(101) == [
        ("standard", "2009-12-29T00:00:00", 363, True),
        ("noleap", "2010-01-01T00:00:00", 1, True),
        ("360_day", "2010-02-21T00:00:00", 51, True),
        ("julian", "2009-12-29T00:00:00", 363, True),
    ]
    # February 30 exists in a 360 day calendar only
    assert cftime.datetime(2000, 2, 30, calendar="360_day").month == 2
    with pytest.raises(ValueError):
        cftime.datetime(2000, 2, 30, calendar="standard")
    difference = cftime.datetime(2001, 1, 1, calendar="noleap") - cftime.datetime(
        2000, 1, 1, calendar="noleap"
    )
    assert difference == datetime.timedelta(days=365)
    assert cftime.date2num(
        cftime.datetime(1582, 10, 15), "days since 1582-10-04", calendar="standard"
    ) == 1  # the 10 days left out in 1582
    assert cftime.num2pydate(1.5, "days since 2000-01-01") == datetime.datetime(2000, 1, 2, 12)


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "cftime" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [200, 300, 400, 500]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
