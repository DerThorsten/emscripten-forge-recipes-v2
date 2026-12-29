import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# brotli is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def data(n):
    import hashlib

    words = [hashlib.sha256(str(i).encode()).hexdigest()[:6] for i in range(200)]
    return " ".join(words[(i * i) % 200] for i in range(n)).encode()


def work(n):
    """Compress in one call and in pieces, decompress; returns plain data."""
    import brotli

    raw = data(n)
    small = brotli.compress(raw, quality=11)
    fast = brotli.compress(raw, quality=1)
    text = brotli.compress(raw, mode=brotli.MODE_TEXT, lgwin=16)

    compressor = brotli.Compressor(quality=5)
    pieces = b"".join(compressor.process(raw[i : i + 1000]) for i in range(0, len(raw), 1000))
    pieces += compressor.finish()

    decompressor = brotli.Decompressor()
    back = b"".join(decompressor.process(pieces[i : i + 300]) for i in range(0, len(pieces), 300))

    with pytest.raises(brotli.error):
        brotli.decompress(small[: len(small) // 2])
    return (
        len(raw),
        len(small) <= len(fast) < len(raw),
        brotli.decompress(small) == raw,
        brotli.decompress(fast) == raw,
        brotli.decompress(text) == raw,
        back == raw,
        decompressor.is_finished(),
        small,
    )


def known_results():
    import brotli

    assert brotli.decompress(brotli.compress(b"")) == b""

    result = work(5000)
    assert result[:-1] == (34999, True, True, True, True, True, True)
    assert len(result[-1]) < 34999 // 4


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "brotli" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [5000, 10000, 15000, 20000]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(1000)
    assert thread_pool.free() == thread_pool.size
