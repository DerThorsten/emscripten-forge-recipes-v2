import os
import sys
import threading

import pyjs
import pytest

THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))  # the flavor

MARKERS = [
    "threads: only in the threads flavor",
    "no_threads: only in the flavor without threads",
    "in_thread: runs in a new Python thread, joined afterwards (only in the threads flavor)",
]


class ThreadPool:
    """The pthread pool of the runtime (`pytester --pool SIZE[/CORES]`)"""

    def __init__(self):
        self.size = int(pyjs._module.pthreadPoolSize)
        self.cores = os.cpu_count()  # the number libraries see

    def free(self):
        """how many threads can still be started: starts them, until it fails"""
        stop = threading.Event()
        started = []
        try:
            while True:
                thread = threading.Thread(target=stop.wait)
                thread.start()
                started.append(thread)
        except RuntimeError:  # can't start new thread
            pass
        stop.set()
        for thread in started:
            thread.join()
        return len(started)


class Plugin:
    """what pytester adds to pytest: the markers and the fixture `thread_pool`"""

    def pytest_configure(self, config):
        for marker in MARKERS:
            config.addinivalue_line("markers", marker)

    def pytest_collection_modifyitems(self, items):
        for item in items:
            names = {marker.name for marker in item.iter_markers()} | set(getattr(item, "fixturenames", ()))
            if not THREADS and names & {"threads", "in_thread", "thread_pool"}:
                item.add_marker(pytest.mark.skip(reason="only in the threads flavor"))
            if THREADS and "no_threads" in names:
                item.add_marker(pytest.mark.skip(reason="only in the flavor without threads"))

    @pytest.hookimpl(wrapper=True)
    def pytest_pyfunc_call(self, pyfuncitem):
        if pyfuncitem.get_closest_marker("in_thread"):
            pyfuncitem.obj = in_new_thread(pyfuncitem.obj)
        return (yield)

    @pytest.fixture
    def thread_pool(self):
        return ThreadPool()


def in_new_thread(function):
    def call(**kwargs):
        errors = []

        def run():
            try:
                function(**kwargs)
            except BaseException as error:  # (also pytest.skip and pytest.fail)
                errors.append(error)

        thread = threading.Thread(target=run)
        thread.start()
        thread.join()
        if errors:
            raise errors[0]

    return call


if __name__ == "__main__":
    retcode = pytest.main(["-s", "-vvv", "-p", "no:faulthandler"], plugins=[Plugin()])
    if retcode != pytest.ExitCode.OK:
        raise RuntimeError(f"pytest failed with return code: {retcode}")
