import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# wrapt is not imported at the top of this file: the first test has to be the
# first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Decorators, proxies and wrappers; returns plain data."""
    import inspect

    import wrapt

    calls = []

    @wrapt.decorator
    def traced(wrapped, instance, args, kwargs):
        calls.append((wrapped.__name__, type(instance).__name__, args))
        return wrapped(*args, **kwargs)

    @traced
    def add(a, b=1):
        """Adds."""
        return a + b

    class Thing:
        @traced
        def method(self, x):
            return x * 2

        @traced
        @classmethod
        def make(cls, x):
            return cls.__name__ + str(x)

        @traced
        @staticmethod
        def static(x):
            return -x

    thing = Thing()
    total = sum(add(i) + thing.method(i) + Thing.static(i) for i in range(n))

    class Counting(wrapt.ObjectProxy):
        def __init__(self, wrapped):
            super().__init__(wrapped)
            self._self_appends = 0

        def append(self, item):
            self._self_appends += 1
            return self.__wrapped__.append(item)

    proxy = Counting([3, 1, 2])
    proxy.append(0)
    proxy.sort()

    wrapper = wrapt.FunctionWrapper(len, lambda wrapped, instance, args, kwargs: wrapped(*args) + 1)
    return (
        total,
        len(calls),
        calls[:3],
        Thing.make(5),
        (add.__name__, add.__doc__, str(inspect.signature(add))),
        (list(proxy), len(proxy), proxy._self_appends, isinstance(proxy, list), proxy == [0, 1, 2, 3]),
        wrapper("abc"),
    )


def known_results():
    import wrapt
    import wrapt._wrappers

    # the C extension is in use, not the Python fallback
    assert wrapt.__wrapt__.BaseObjectProxy is wrapt._wrappers.ObjectProxy
    assert wrapt.FunctionWrapper is wrapt._wrappers.FunctionWrapper

    # per i: (i + 1) + 2 i - i = 2 i + 1; the sum up to 10 is 100
    assert work(10) == (
        100,
        30,
        [("add", "NoneType", (0,)), ("method", "Thing", (0,)), ("static", "NoneType", (0,))],
        "Thing5",
        ("add", "Adds.", "(a, b=1)"),
        ([0, 1, 2, 3], 4, 1, True, True),
        4,
    )


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "wrapt" not in sys.modules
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
def test_synchronized_in_two_threads():
    # wrapt.synchronized: one lock per object, taken by both threads
    import time

    import wrapt

    class Counter:
        def __init__(self):
            self.value = 0
            self.inside = 0
            self.overlaps = 0

        @wrapt.synchronized
        def increment(self):
            self.inside += 1
            self.overlaps += self.inside > 1
            value = self.value
            time.sleep(0.0005)  # lets the other thread run
            self.value = value + 1
            self.inside -= 1

    counter = Counter()

    def many(_):
        for _ in range(200):
            counter.increment()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(many, range(2)))
    assert (counter.value, counter.overlaps) == (400, 0)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
