import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# frozenlist is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Fill, change, freeze and compare a FrozenList; returns plain data."""
    from frozenlist import FrozenList

    items = FrozenList(range(n))
    items.append(n)
    items.insert(0, -1)
    items.extend([5, 5])
    items.remove(5)
    del items[1]
    items.reverse()
    items[0] = "first"
    assert not items.frozen
    with pytest.raises(RuntimeError):
        hash(items)

    items.freeze()
    assert items.frozen
    for change in (
        lambda: items.append(1),
        lambda: items.pop(),
        lambda: items.clear(),
        lambda: items.__setitem__(0, 1),
    ):
        with pytest.raises(RuntimeError):
            change()
    return (
        len(items),
        items[:3],
        items[-1],
        items.count(5),
        items.index(n),
        hash(items) == hash(tuple(items)),
        items == FrozenList(list(items)),
        sum(x for x in items if isinstance(x, int)),
    )


def known_results():
    import frozenlist

    # the Cython extension is in use, not the Python fallback
    assert frozenlist.FrozenList.__module__ == "frozenlist._frozenlist"
    assert frozenlist.FrozenList is not frozenlist.PyFrozenList

    # -1, 1..10 without the first 5, then 5, 5; reversed; the first replaced
    assert work(10) == (12, ["first", 5, 10], -1, 1, 2, True, True, 54)


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "frozenlist" not in sys.modules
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
def test_frozen_list_in_another_thread():
    from frozenlist import FrozenList

    items = FrozenList(range(1000))
    items.freeze()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda _: (sum(items), hash(items)), range(4))) == [
            (499500, hash(tuple(range(1000))))
        ] * 4


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
