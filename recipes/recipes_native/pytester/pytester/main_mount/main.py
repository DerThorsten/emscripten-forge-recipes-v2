import asyncio
import os
import sys

import pytest

THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))  # the flavor

MARKERS = [
    "threads: only in the threads flavor",
    "no_threads: only in the flavor without threads",
    "main_thread: not in the run that has all of pytest in a Python thread",
]


class ThreadPool:
    """The pthread pool of the runtime (`pytester --pool SIZE[/CORES]`)"""

    def __init__(self):
        import pyjs

        self._pyjs = pyjs
        self.size = int(pyjs._module.pthreadPoolSize)
        self.cores = os.cpu_count()  # the number libraries see

    def free(self):
        """how many workers no thread has"""
        # (the worker of a finished Python thread comes back in the event loop)
        if self._pyjs.can_run_sync():
            self._pyjs.run_sync(asyncio.sleep(0.05))
        return int(self._pyjs._module._thread_workers().unused)


class Plugin:
    """what pytester adds to pytest: the markers and the fixture `thread_pool`"""

    def __init__(self, in_thread):
        self.in_thread = in_thread

    def pytest_configure(self, config):
        for marker in MARKERS:
            config.addinivalue_line("markers", marker)

    def pytest_collection_modifyitems(self, items):
        def skip(item, reason):
            item.add_marker(pytest.mark.skip(reason=reason))

        for item in items:
            # (only the main thread knows the pool)
            uses_pool = "thread_pool" in getattr(item, "fixturenames", ())
            if not THREADS and (uses_pool or item.get_closest_marker("threads")):
                skip(item, "only in the threads flavor")
            if THREADS and item.get_closest_marker("no_threads"):
                skip(item, "only in the flavor without threads")
            if self.in_thread and (uses_pool or item.get_closest_marker("main_thread")):
                skip(item, "only on the main thread")

    @pytest.fixture
    def thread_pool(self):
        return ThreadPool()


def run_tests(in_thread=False):
    retcode = pytest.main(["-s", "-vvv", "-p", "no:faulthandler"], plugins=[Plugin(in_thread)])
    if retcode != pytest.ExitCode.OK:
        raise RuntimeError(f"pytest failed with return code: {retcode}")


if __name__ == "__main__":
    run_tests()
