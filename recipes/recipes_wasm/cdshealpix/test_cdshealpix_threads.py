import sys
import threading

import numpy as np
import pytest

# The ABI flavor of the runtime and of cdshealpix: with or without threads.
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
# as code in a notebook does. (cdshealpix 0.9.0 build 0 for wasm64 wanted a
# rayon pool with one thread per core in every call; it is serial on wasm32.)
BUSY = park(free_threads() - 4)
FREE = 4 if THREADS else 0

import cdshealpix  # noqa: E402
from cdshealpix.nested import healpix_to_lonlat, lonlat_to_healpix, neighbours  # noqa: E402

DEPTH = 6
IPIX = np.arange(12 * 4**DEPTH, dtype=np.uint64)


def teardown_module():
    unpark(*BUSY)


def round_trip(**num_threads):
    lon, lat = healpix_to_lonlat(IPIX, DEPTH, **num_threads)
    np.testing.assert_array_equal(lonlat_to_healpix(lon, lat, DEPTH, **num_threads), IPIX)
    ring = cdshealpix.to_ring(IPIX, DEPTH, **num_threads)
    assert sorted(ring) == list(IPIX)
    np.testing.assert_array_equal(cdshealpix.from_ring(ring, DEPTH, **num_threads), IPIX)
    assert neighbours(IPIX[:100], DEPTH, **num_threads).shape == (100, 9)
    return True


def test_known_value():
    # the centre of the first base cell
    lon, lat = healpix_to_lonlat(np.array([0], dtype=np.uint64), 0)
    np.testing.assert_allclose(lon.deg, [45])
    np.testing.assert_allclose(lat.deg, [np.degrees(np.arcsin(2 / 3))])


@pytest.mark.parametrize("num_threads", [None, 1, 2, 8])
def test_round_trip(num_threads):
    assert free_threads() == FREE
    round_trip(**({} if num_threads is None else {"num_threads": num_threads}))
    # more threads than there are is not an error, and no thread is kept
    assert free_threads() == FREE


def test_python_threads():
    if not THREADS:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
        return
    results = [None] * 4

    def work(i):
        results[i] = round_trip()

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(TIMEOUT)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert results == [True] * 4
    assert free_threads() == FREE
