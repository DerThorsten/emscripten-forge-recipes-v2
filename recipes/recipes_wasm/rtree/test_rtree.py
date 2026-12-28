import threading

import pytest


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    from rtree import index

    # with a callback, which is made and called in this thread
    idx = index.Index((i, (i, i, i + 1, i + 1), None) for i in range(1000))
    assert sorted(idx.intersection((10.5, 10.5, 12.5, 12.5))) == [10, 11, 12]


def test_intersection():
    from rtree import index

    idx = index.Index()
    idx.insert(0, (0, 0, 1, 1))
    idx.insert(1, (5, 5, 6, 6))
    assert list(idx.intersection((0, 0, 2, 2))) == [0]
    assert list(idx.nearest((5.5, 5.5, 5.5, 5.5), 1)) == [1]


def test_objects_and_delete():
    from rtree import index

    idx = index.Index()
    idx.insert(0, (0, 0, 1, 1), obj=b"hello wasm64")
    assert list(idx.intersection((0, 0, 10, 10), objects="raw")) == [b"hello wasm64"]
    assert idx.count((0, 0, 10, 10)) == 1
    idx.delete(0, (0, 0, 1, 1))
    assert idx.count((0, 0, 10, 10)) == 0


def test_stream():
    # libspatialindex calls back into Python for each item
    from rtree import index

    idx = index.Index((i, (i, i, i + 1, i + 1), {"i": i}) for i in range(1000))
    assert len(idx) == 1000
    found = idx.intersection((10.5, 10.5, 12.5, 12.5), objects="raw")
    assert sorted(item["i"] for item in found) == [10, 11, 12]


def test_file(tmp_path):
    from rtree import index

    name = str(tmp_path / "index")
    idx = index.Index(name)
    idx.insert(7, (0, 0, 1, 1), obj="stored")
    idx.close()
    idx = index.Index(name)
    assert [item.object for item in idx.intersection((0, 0, 1, 1), objects=True)] == ["stored"]


@pytest.mark.threads
def test_threads():
    # the main thread and two others, each with an index of its own
    from rtree import index

    results = {}

    def work(start):
        idx = index.Index()
        for i in range(500):
            idx.insert(i, (start + i, 0, start + i + 0.5, 1))
        results[start] = [
            next(iter(idx.nearest((start + i, 0, start + i, 0), 1))) for i in range(500)
        ]

    threads = [threading.Thread(target=work, args=(start,)) for start in (1000, 2000)]
    for thread in threads:
        thread.start()
    work(0)
    for thread in threads:
        thread.join()
    assert results == {start: list(range(500)) for start in (0, 1000, 2000)}
