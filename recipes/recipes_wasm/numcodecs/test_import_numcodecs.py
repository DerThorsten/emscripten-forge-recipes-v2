import sys
import threading

import numpy as np
import pytest

# (numcodecs is not imported here: the first test imports it in a thread)

# many blocks: Blosc uses its threads only for more than one block
DATA = np.arange(4_000_000, dtype="i8")
ASKED = 64  # more threads than any pool here has


def blosc_round_trip():
    from numcodecs import Blosc

    codec = Blosc(cname="zstd", clevel=3)
    back = np.frombuffer(codec.decode(codec.encode(DATA)), dtype="i8")
    return np.array_equal(back, DATA)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "numcodecs" not in sys.modules
    import numcodecs  # noqa: F401

    # outside of the main thread Blosc works without its pool (numcodecs'
    # rule, `blosc.use_threads`): only this thread is taken
    assert blosc_round_trip()
    assert thread_pool.free() == thread_pool.size - 1


def test_import_numcodecs():
    import numcodecs  # noqa: F401
    from numcodecs.blosc import Blosc  # noqa: F401


def test_codec_roundtrip():
    from numcodecs import Blosc, Zstd, LZ4, Zlib

    data = np.arange(10000, dtype="i4")
    for codec in (Blosc(cname="zstd", clevel=3), Zstd(level=3), LZ4(), Zlib(level=3)):
        enc = codec.encode(data)
        dec = np.frombuffer(codec.decode(enc), dtype="i4")
        assert np.array_equal(dec, data)


@pytest.mark.threads
def test_blosc_keeps_a_thread_per_core(thread_pool):
    from numcodecs import blosc

    # numcodecs' default: a thread per core (at most 8)
    assert blosc.get_nthreads() == thread_pool.cores
    assert blosc_round_trip()
    # the pool of Blosc ran: its threads are kept
    assert thread_pool.free() == thread_pool.size - thread_pool.cores
    # ... until another number is set
    blosc.set_nthreads(1)
    assert thread_pool.free() == thread_pool.size
    assert blosc_round_trip()
    blosc.set_nthreads(thread_pool.cores)


@pytest.mark.threads
def test_blosc_more_threads_than_free(thread_pool):
    from numcodecs import blosc

    stop = threading.Event()
    try:
        # more than the pool has: Blosc goes on with what it got (it failed
        # before, and held the threads it had got for good)
        blosc.set_nthreads(ASKED)
        assert blosc_round_trip()
        assert blosc.get_nthreads() == thread_pool.size
        blosc.set_nthreads(1)
        # one thread is free: no pool of one, the calling thread does it
        for _ in range(thread_pool.size - 1):
            threading.Thread(target=stop.wait).start()
        blosc.set_nthreads(ASKED)
        assert blosc_round_trip()
        assert blosc.get_nthreads() == 1
        assert thread_pool.free() == 1
        # no thread is free
        threading.Thread(target=stop.wait).start()
        blosc.set_nthreads(ASKED)
        assert blosc_round_trip()
        assert blosc.get_nthreads() == 1
    finally:
        stop.set()
        blosc.set_nthreads(thread_pool.cores)


@pytest.mark.threads
def test_python_threads_next_to_the_pool(thread_pool):
    assert blosc_round_trip()  # Blosc has its threads again
    free = thread_pool.size - thread_pool.cores
    if not free:
        return
    results = []
    threads = [
        threading.Thread(target=lambda: results.append(blosc_round_trip()), daemon=True)
        for _ in range(free)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert results == [True] * free


@pytest.mark.no_threads
def test_blosc_without_threads():
    from numcodecs import blosc

    # asking for threads is not an error: the calling thread does the work
    blosc.set_nthreads(ASKED)
    assert blosc_round_trip()
    assert blosc.get_nthreads() == 1
