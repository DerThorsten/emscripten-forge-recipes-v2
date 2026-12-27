import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# multidict is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Headers with repeated keys in a MultiDict; returns plain data."""
    from multidict import CIMultiDict, MultiDict, MultiDictProxy, istr

    md = MultiDict()
    for i in range(n):
        md.add(f"key{i % 7}", i)
    md.extend([("extra", "a"), ("extra", "b")])
    last = md.popone("key0")
    del md["key1"]
    md["key2"] = "only"  # replaces every value of key2

    ci = CIMultiDict(md)
    ci.add("Content-Type", "text/html")
    ci.add("content-type", "text/plain")
    proxy = MultiDictProxy(ci)
    with pytest.raises(TypeError):
        proxy["x"] = 1
    copy = md.copy()
    copy.update(key3="new")
    return (
        len(md),
        last,
        md.getall("key3")[:3],
        md.getone("key2"),
        md.getall("extra"),
        list(md.keys())[:4],
        md.get("key1", "gone"),
        proxy.getall("CONTENT-TYPE"),
        istr("Content-Type") in ci and "KEY3" in ci and "KEY3" not in md,
        (copy.getall("key3"), len(md.getall("key3"))),
        md == MultiDict(list(md.items())),
    )


def known_results():
    import multidict

    # the C extension is in use, not the Python fallback
    assert multidict._compat.USE_EXTENSIONS
    assert "multidict._multidict" in sys.modules
    assert "multidict._multidict_py" not in sys.modules

    # 70 values: 10 per key; one of key0 popped, key1 deleted (10),
    # key2 replaced by one value (9 fewer), 2 extra
    assert work(70) == (
        52,
        0,
        [3, 10, 17],
        "only",
        ["a", "b"],
        ["key2", "key3", "key4", "key5"],
        "gone",
        ["text/html", "text/plain"],
        True,
        (["new"], 10),
        True,
    )


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "multidict" not in sys.modules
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
def test_keeps_no_thread(thread_pool):
    work(70)
    assert thread_pool.free() == thread_pool.size
