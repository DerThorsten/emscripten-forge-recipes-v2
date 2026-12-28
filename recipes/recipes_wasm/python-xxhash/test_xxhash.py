import sys
import threading

import pytest


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "xxhash" not in sys.modules
    import xxhash

    assert xxhash.xxh64_hexdigest(b"") == "ef46db3751d8e999"


def test_known_digests():
    import xxhash

    # reference values from xxHash's own test vectors (empty input, seed 0)
    assert xxhash.xxh32_hexdigest(b"") == "02cc5d05"
    assert xxhash.xxh64_hexdigest(b"") == "ef46db3751d8e999"
    assert xxhash.xxh3_64_hexdigest(b"") == "2d06800538d394c2"
    assert xxhash.xxh3_128_hexdigest(b"") == "99aa06d3014798d86001c324468d497f"


def test_streaming_equals_oneshot():
    import xxhash

    data = bytes(range(256)) * 1000
    h = xxhash.xxh3_64()
    for i in range(0, len(data), 4096):
        h.update(data[i:i + 4096])
    assert h.intdigest() == xxhash.xxh3_64_intdigest(data)


def test_seed_and_copy():
    import xxhash

    a = xxhash.xxh64(b"hello", seed=42)
    b = a.copy()
    b.update(b" world")
    assert a.hexdigest() == xxhash.xxh64_hexdigest(b"hello", seed=42)
    assert b.hexdigest() == xxhash.xxh64_hexdigest(b"hello world", seed=42)
    assert a.hexdigest() != xxhash.xxh64_hexdigest(b"hello")


@pytest.mark.threads
def test_one_hash_from_several_threads(thread_pool):
    # xxhash gives the GIL back while it hashes and locks the hash object:
    # updates with the same block give the same digest in any order
    import xxhash

    block = bytes(range(256)) * 16384
    shared = xxhash.xxh3_128()
    oneshot = [None] * 3
    barrier = threading.Barrier(3)

    def work(i):
        barrier.wait()
        for _ in range(5):
            shared.update(block)
        oneshot[i] = xxhash.xxh64_intdigest(block)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert shared.digest() == xxhash.xxh3_128_digest(block * 15)
    assert oneshot == [xxhash.xxh64_intdigest(block)] * 3
    assert thread_pool.free() == thread_pool.size
