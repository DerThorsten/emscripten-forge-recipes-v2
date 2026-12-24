import sys
import threading

import pytest

# The ABI flavor of the runtime and of mocpy: with or without threads.
THREADS = sys._emscripten_info.pthreads
TIMEOUT = 120  # seconds; a deadlock fails a test instead of hanging


def park(limit):
    """Starts threads that only wait: as many as the runtime can still start
    (its pthread pool is fixed, one thread more fails), at most `limit`."""
    stop = threading.Event()
    threads = []
    try:
        for _ in range(limit):
            thread = threading.Thread(target=stop.wait)
            thread.start()
            threads.append(thread)
    except RuntimeError:
        pass
    return stop, threads


def unpark(stop, threads):
    stop.set()
    for thread in threads:
        thread.join()


def free_threads():
    """How many threads the runtime can still start. No threads flavor: 0."""
    parked = park(64)
    unpark(*parked)
    return len(parked[1])


# A kernel in the browser has the default pthread pool of pyjs, 4 threads; the
# runtime of this test has 16. All but 4 are kept busy, so that the tests run
# as code in a notebook does. (mocpy 0.21.0 build 0 for wasm64 wanted rayon
# pools of 8 threads, or of one per core; it is serial on wasm32.)
BUSY = park(free_threads() - 4)
FREE = 4 if THREADS else 0

import astropy.units as u  # noqa: E402
from astropy.coordinates import Latitude, Longitude  # noqa: E402
from mocpy import MOC  # noqa: E402

LON = [10, 50, 120, 200] * u.deg
LAT = [-30, 0, 20, 60] * u.deg
RADIUS = 2 * u.deg
# the part of the sky a cone of 2 degrees covers; a MOC of depth 8 has all
# cells the cone touches, so somewhat more
CONE = 3.05e-4


def teardown_module():
    unpark(*BUSY)


def cones(**n_threads):
    mocs = MOC.from_cones(LON, LAT, radius=RADIUS, max_depth=8, **n_threads)
    assert len(mocs) == 4
    for i, moc in enumerate(mocs):
        inside = moc.contains_lonlat(Longitude(LON), Latitude(LAT))
        assert list(inside) == [j == i for j in range(4)]
        assert CONE < moc.sky_fraction < 1.5 * CONE
    union = mocs[0].union(*mocs[1:])
    for strategy in ("small_cones", "large_cones"):
        moc = MOC.from_cones(
            LON, LAT, radius=RADIUS, max_depth=8, union_strategy=strategy, **n_threads
        )
        assert moc.contains_lonlat(Longitude(LON), Latitude(LAT)).all()
        assert moc.sky_fraction == pytest.approx(union.sky_fraction, rel=0.05)
    # sorts its ranges: in parallel where the crate uses rayon
    points = MOC.from_lonlat(Longitude(LON), Latitude(LAT), max_norder=7)
    assert points.sky_fraction == pytest.approx(4 / (12 * 4**7))
    return True


@pytest.mark.parametrize("n_threads", [None, 1, 2, 8])
def test_cones(n_threads):
    assert free_threads() == FREE
    cones(**({} if n_threads is None else {"n_threads": n_threads}))
    # more threads than there are is not an error, and no thread is kept
    assert free_threads() == FREE


def test_python_threads():
    if not THREADS:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
        return
    results = [None] * 4

    def work(i):
        results[i] = cones()

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(TIMEOUT)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert results == [True] * 4
    assert free_threads() == FREE
