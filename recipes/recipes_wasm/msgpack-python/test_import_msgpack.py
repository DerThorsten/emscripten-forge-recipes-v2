import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (msgpack is not imported here: the first test imports it in a thread)


def data(count):
    return {
        "name": "emscripten-forge",
        "numbers": list(range(count)),
        "floats": [i / 7 for i in range(count)],
        "nested": [{"id": i, "text": f"item {i} ü", "blob": bytes([i % 256]) * 10} for i in range(count)],
        "none": None,
        "flags": [True, False],
        "big": 2**63 - 1,
    }


def work(count):
    """pack and unpack, in one piece and as a stream"""
    import msgpack

    packed = msgpack.packb(data(count))
    unpacker = msgpack.Unpacker()
    stream = []
    for start in range(0, len(packed) * 2, 1000):  # the same object twice, in pieces
        unpacker.feed((packed * 2)[start : start + 1000])
        stream.extend(unpacker)
    return packed, msgpack.unpackb(packed), stream


def check(result, count):
    packed, unpacked, stream = result
    assert unpacked == data(count)
    assert stream == [data(count)] * 2


def known_results():
    import msgpack

    # the C extension, not the pure Python fallback
    assert msgpack.Packer.__module__ == "msgpack._cmsgpack"
    assert msgpack.Unpacker.__module__ == "msgpack._cmsgpack"
    assert msgpack.packb({"a": 1}) == b"\x81\xa1a\x01"
    assert msgpack.packb([1, 2, 3]) == b"\x93\x01\x02\x03"
    assert msgpack.unpackb(b"\x82\xa1k\xc3\xa1v\xcb?\xf8\x00\x00\x00\x00\x00\x00") == {"k": True, "v": 1.5}
    with pytest.raises(msgpack.ExtraData):
        msgpack.unpackb(b"\x01\x02")
    check(work(50), 50)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "msgpack" not in sys.modules
    known_results()


def test_known_results():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    counts = list(range(100, 900, 100))
    expected = [work(count) for count in counts]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, counts)) == expected


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(50)
    assert thread_pool.free() == thread_pool.size
