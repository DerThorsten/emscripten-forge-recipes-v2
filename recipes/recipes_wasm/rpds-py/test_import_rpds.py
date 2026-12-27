import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# rpds is not imported at the top of this file: the first test has to be the
# first import, and it runs in a Python thread (threads flavor)


def work(n, start=None):
    """Build persistent structures step by step; returns plain data."""
    from rpds import HashTrieMap, HashTrieSet, List, Queue

    mapping = HashTrieMap() if start is None else start
    versions = [mapping]
    for i in range(n):
        mapping = mapping.insert(f"key{i}", i * i)
        if i % 100 == 0:
            versions.append(mapping)
    for i in range(0, n, 3):
        mapping = mapping.remove(f"key{i}")

    evens = HashTrieSet(range(0, n, 2))
    threes = HashTrieSet(range(0, n, 3))

    stack = List()
    queue = Queue()
    for i in range(n):
        stack = stack.push_front(i)
        queue = queue.enqueue(i)
    for _ in range(n // 2):
        stack = stack.rest
        queue = queue.dequeue()

    return (
        len(mapping),
        sum(mapping.values()),
        [len(version) for version in versions],  # the old versions are unchanged
        sorted(evens & threes)[:5],
        len(evens | threes),
        len(evens - threes),
        stack.first,
        queue.peek(),
        mapping == HashTrieMap(dict(mapping)),
        hash(HashTrieSet([1, 2, 3])) == hash(HashTrieSet([3, 2, 1])),
    )


def known_results():
    assert work(1000) == (
        666,
        221555889,  # the squares below 1000 without those of the multiples of 3
        [0, 1, 101, 201, 301, 401, 501, 601, 701, 801, 901],
        [0, 6, 12, 18, 24],
        667,
        333,
        499,
        500,
        True,
        True,
    )


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "rpds" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [2000, 3000, 4000, 5000]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_one_map_in_two_threads():
    # both threads build on the same map; it is not changed by either
    from rpds import HashTrieMap

    start = HashTrieMap({"start": 7})
    serial = work(2000, start)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(work, 2000, start) for _ in range(2)]
        assert [future.result() for future in futures] == [serial, serial]
    assert start == HashTrieMap({"start": 7})


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(100)
    assert thread_pool.free() == thread_pool.size


def test_hash_trie_map():
    from rpds import HashTrieMap

    original = HashTrieMap({"key": "value"})
    updated = original.insert("key", "updated")

    assert original["key"] == "value"
    assert updated["key"] == "updated"
