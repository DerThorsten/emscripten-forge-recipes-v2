# Smoke test of pyjs-dev in a browser (run by pyjs-code-runner, see
# recipe.yaml): python <-> JavaScript in both directions. Any exception fails
# the run. (The full test suite runs in the CI of the pyjs repository.)
import pyjs
from pyjs import js

# python -> JavaScript
assert js.Math.max(3, 7) == 7
assert js.Array.of(1, 2, 3).length == 3

# JavaScript -> python
add = js.Function("f", "return f(2, 3)")
assert add(lambda a, b: a + b) == 5

# deep conversion
assert pyjs.to_py(js.JSON.parse('{"a": [1, 2, {"b": "c"}]}')) == {"a": [1, 2, {"b": "c"}]}

# threaded flavor: python threads really run (and in parallel to this one)
import sys

if sys._emscripten_info.pthreads:
    import threading
    from concurrent.futures import ThreadPoolExecutor

    seen = []
    thread = threading.Thread(target=lambda: seen.append(threading.get_ident()))
    thread.start()
    thread.join()
    assert seen and seen[0] != threading.get_ident()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda x: x * x, range(10))) == [x * x for x in range(10)]

    # time.sleep in a thread (pyjs replaces time.sleep on the main thread)
    import time

    start = time.monotonic()
    thread = threading.Thread(target=time.sleep, args=(0.2,))
    thread.start()
    thread.join()
    assert time.monotonic() - start >= 0.2

    # the first import of an extension module happens in a thread
    # (python-cjkcodecs); this thread catches up while it waits in join
    assert "_codecs_jp" not in sys.modules
    encoded = []
    thread = threading.Thread(target=lambda: encoded.append("日本".encode("shift_jis")))
    thread.start()
    thread.join()
    assert encoded[0].decode("shift_jis") == "日本"

    # a thread loads a library that needs another one (libxml2.so: libz.so)
    import ctypes

    loaded = []
    thread = threading.Thread(
        target=lambda: loaded.append(ctypes.CDLL(sys.prefix + "/lib/libxml2.so"))
    )
    thread.start()
    thread.join()
    assert loaded and loaded[0].xmlCheckVersion(0) is not None

    # libz.so was only loaded because libxml2.so needs it: every thread uses
    # the same copy of it (its crc table, data of the library, has one
    # address; emscripten-core patch 0015)
    def crc_table():
        libz = ctypes.CDLL(sys.prefix + "/lib/libz.so")
        libz.get_crc_table.restype = ctypes.c_void_p
        return libz.get_crc_table()

    tables = [crc_table()]
    thread = threading.Thread(target=lambda: tables.append(crc_table()))
    thread.start()
    thread.join()
    assert tables[0] == tables[1], tables
    print("pyjs thread test passed")

    # --- the runtime is linked with emscripten-core build 16 or newer ---
    import os

    def js_bool(code):
        """a JavaScript expression about the runtime of the calling thread"""
        return bool(js.Function("module", f"return !!({code});")(pyjs._module))

    # patch 0017: no set of finished threads that are left out when a library
    # is loaded
    assert not js_bool("module.PThread.finishedThreads"), "emscripten-core without patch 0017"

    # patch 0018: the number of cores is half of the pool of thread workers
    # (at most the cores of the machine), the same in every thread
    pool = int(js.Function("module", "return module.pthreadPoolSize ?? 4;")(pyjs._module))
    cores = max(1, min(int(js.navigator.hardwareConcurrency), pool // 2))
    counts = [os.cpu_count()]
    thread = threading.Thread(target=lambda: counts.append(os.cpu_count()))
    thread.start()
    thread.join()
    assert counts == [cores, cores], (counts, cores, pool)
    print("pyjs cpu count test passed:", cores, "of a pool of", pool)

    # --- the runtime is linked with emscripten-core build 17 or newer ---
    # patch 0021: a thread that cannot start (every worker of the pool is in
    # use) keeps no memory. It kept its stack, 32 MiB each time.
    def heap_size():
        return int(js.Function("module", "return module.wasmMemory.buffer.byteLength;")(pyjs._module))

    stop = threading.Event()
    parked = [threading.Thread(target=stop.wait) for _ in range(pool)]
    for thread in parked:
        thread.start()
    before = heap_size()
    for _ in range(200):
        try:
            threading.Thread(target=stop.wait).start()
        except RuntimeError as error:
            assert "can't start new thread" in str(error), error
        else:
            raise AssertionError("a thread started although the pool was in use")
    grown = heap_size() - before
    stop.set()
    for thread in parked:
        thread.join()
    assert grown < 2**26, f"200 failed thread starts took {grown >> 20} MiB (emscripten-core without patch 0021)"
    print("pyjs failed thread starts keep no memory test passed")

    # patch 0019: the main thread loads a library while threads start that
    # still have to load a library which needs another one. Two tiny wasm32
    # libraries: libpyjs_test_needed.so (`int pyjs_test_needed_value(void)`,
    # 42) and libpyjs_test_needs.so, which needs it
    # (`int pyjs_test_needs_value(void)`, that value + 1); built with
    # `emcc -pthread -fPIC -O1 -sSIDE_MODULE=1`.
    if sys.maxsize < 2**32:
        import _thread
        import base64
        import tempfile

        needed_so = (
            "AGFzbQEAAAAAGAhkeWxpbmsuMAEEAAAAAAYHBndhc20zMgEOA2AAAX9gAABgAn9/AX8CRwMDZW52"
            "Bm1lbW9yeQIDAICABANlbnYMcHRocmVhZF9zZWxmAAADZW52G2Vtc2NyaXB0ZW5fYnVpbHRpbl9t"
            "ZW1hbGlnbgACAwUEAQABAAYGAX8BQQALB1wEEV9fd2FzbV9jYWxsX2N0b3JzAAIWcHlqc190ZXN0"
            "X25lZWRlZF92YWx1ZQADFF9lbXNjcmlwdGVuX3Rsc19mcmVlAAQUX2Vtc2NyaXB0ZW5fdGxzX2lu"
            "aXQABQo9BAIACwQAQSoLAgALMAEDf0EAIQAQACIBKAJkIgIEQCABQQA2AmQgAg8LIwAEf0EBJABB"
            "AEEAEAEFIAALCw=="
        )
        needs_so = (
            "AGFzbQEAAAAAMghkeWxpbmsuMAEEAAAAAAIYARZsaWJweWpzX3Rlc3RfbmVlZGVkLnNvBgcGd2Fz"
            "bTMyAQ4DYAABf2AAAGACf38BfwJkBANlbnYGbWVtb3J5AgMAgIAEA2VudhZweWpzX3Rlc3RfbmVl"
            "ZGVkX3ZhbHVlAAADZW52DHB0aHJlYWRfc2VsZgAAA2VudhtlbXNjcmlwdGVuX2J1aWx0aW5fbWVt"
            "YWxpZ24AAgMFBAEAAQAGBgF/AUEACwdbBBFfX3dhc21fY2FsbF9jdG9ycwADFXB5anNfdGVzdF9u"
            "ZWVkc192YWx1ZQAEFF9lbXNjcmlwdGVuX3Rsc19mcmVlAAUUX2Vtc2NyaXB0ZW5fdGxzX2luaXQA"
            "BgpABAIACwcAEABBAWoLAgALMAEDf0EAIQAQASIBKAJkIgIEQCABQQA2AmQgAg8LIwAEf0EBJABB"
            "AEEAEAIFIAALCw=="
        )

        def write(name, content):
            path = os.path.join(tempfile.mkdtemp(), name)
            with open(path, "wb") as file:
                file.write(base64.b64decode(content))
            return path

        needed = write("libpyjs_test_needed.so", needed_so)
        os.environ["LD_LIBRARY_PATH"] = os.path.dirname(needed) + ":" + os.environ.get("LD_LIBRARY_PATH", "")
        first = write("libpyjs_test_needs.so", needs_so)
        second = write("libpyjs_test_needs.so", needs_so)
        assert ctypes.CDLL(first).pyjs_test_needs_value() == 43

        go = threading.Event()
        answers = []

        def started_while_a_library_loads():
            go.wait(60)
            # (emscripten's entry of a library in this thread's worker has
            # the library's exports once it is loaded; a call into a library
            # that is not would trap)
            usable = js.Function(
                "module", "path", "return typeof module.LDSO.loadedLibsByName[path]?.exports === 'object';"
            )(pyjs._module, first)
            answers.append(ctypes.CDLL(first).pyjs_test_needs_value() if usable else "not usable")

        # (not threading.Thread: its start() waits until the thread runs)
        handles = [_thread.start_joinable_thread(started_while_a_library_loads) for _ in range(3)]
        assert ctypes.CDLL(second).pyjs_test_needs_value() == 43
        go.set()
        for handle in handles:
            handle.join(60)
        assert answers == [43, 43, 43], answers
        print("pyjs library loaded while threads start test passed")

        # patch 0022: a thread loads a library that needs another one while
        # two threads only wait and this thread waits in join. The waiting
        # threads load the library too, and ask the main thread where the
        # needed one is; it did not answer, and nothing came back (not even
        # a join with a timeout).
        stop = threading.Event()
        waiting = [threading.Thread(target=stop.wait, daemon=True) for _ in range(2)]
        for thread in waiting:
            thread.start()
        third = write("libpyjs_test_needs.so", needs_so)
        values = []
        thread = threading.Thread(target=lambda: values.append(ctypes.CDLL(third).pyjs_test_needs_value()), daemon=True)
        thread.start()
        thread.join(60)
        stop.set()
        assert values == [43], "a library loaded in a thread while other threads wait did not come back"
        for thread in waiting:
            thread.join()
        print("pyjs library loaded in a thread while threads wait test passed")

    # JavaScript in a thread. Each thread is a web worker with JavaScript
    # objects of its own.
    import asyncio

    def in_thread(function):
        """the result of `function()` run in a new thread (or its exception)"""
        result = []

        def run():
            try:
                result.append((True, function()))
            except BaseException as error:
                result.append((False, error))

        thread = threading.Thread(target=run)
        thread.start()
        thread.join()
        ok, value = result[0]
        if not ok:
            raise value
        return value

    def use_js():
        assert js.Math.max(3, 7) == 7
        assert js.Function("f", "return f(2, 3)")(lambda a, b: a + b) == 5
        assert pyjs.to_py(js.JSON.parse('{"a": [1, {"b": "c"}]}')) == {"a": [1, {"b": "c"}]}
        assert pyjs.to_py(pyjs.to_js({"a": [1, 2]})) == {"a": [1, 2]}
        # (a thread is a worker: it has no `window`, also when this one has)
        return str(js.globalThis.constructor.name), js.Array.of(1, 2, 3)

    # (several times: a later thread gets the worker of an earlier one)
    for _ in range(6):
        scope, array_of_thread = in_thread(use_js)
        assert scope == "DedicatedWorkerGlobalScope", scope

        # an object of another thread cannot be used, in both directions
        try:
            array_of_thread.length
        except RuntimeError as error:
            assert "another thread" in str(error), error
        else:
            raise AssertionError("used a JavaScript object of another thread")
        del array_of_thread

    array_of_main = js.Array.of(1, 2, 3)

    def use_foreign():
        try:
            array_of_main.length
        except RuntimeError as error:
            return str(error)

    assert "another thread" in in_thread(use_foreign)

    # a JavaScript error raised in a thread and caught in another one (the
    # result of a thread pool): its texts are there, its JavaScript object
    # is not (IPython asks every exception for `_render_traceback_`)
    try:
        in_thread(lambda: js.JSON.parse("{not json"))
    except pyjs.JSException as error:
        assert error.name == "SyntaxError" and error.message, error
        assert "SyntaxError" in str(error)
        assert not hasattr(error, "_render_traceback_")
    else:
        raise AssertionError("no JSException from the thread")
    assert array_of_main.length == 3
    print("pyjs JavaScript in threads test passed")

    # Waiting for JavaScript promises in a thread (JSPI)
    if pyjs.jspi_enabled():
        later = "return new Promise((resolve) => setTimeout(() => resolve(value), 20));"

        def wait_in_thread():
            assert pyjs.can_run_sync()
            # run_sync of a promise
            assert pyjs.run_sync(js.Function("value", later)(42)) == 42

            # awaiting promises in an event loop, next to asyncio's own waiting
            async def main():
                fetched = await js.Function("value", later)("a")
                await asyncio.sleep(0.01)
                both = await asyncio.gather(js.Function("value", later)("b"), asyncio.sleep(0.01, "c"))
                return [fetched, *both]

            assert asyncio.run(main()) == ["a", "b", "c"]
            # run_sync of a coroutine
            assert pyjs.run_sync(main()) == ["a", "b", "c"]
            return True

        for _ in range(6):
            assert in_thread(wait_in_thread)

        # another thread wakes an event loop that waits suspended
        ready = threading.Event()
        shared = {}

        def wait_for_main():
            async def main():
                shared["loop"] = asyncio.get_running_loop()
                shared["future"] = shared["loop"].create_future()
                ready.set()
                return await shared["future"]

            shared["result"] = asyncio.run(main())

        thread = threading.Thread(target=wait_for_main)
        thread.start()
        ready.wait()
        time.sleep(0.1)
        shared["loop"].call_soon_threadsafe(shared["future"].set_result, "woken")
        thread.join()
        assert shared["result"] == "woken"

        # two threads suspended at the same time
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert list(pool.map(lambda x: pyjs.run_sync(js.Function("value", later)(x)), range(4))) == [0, 1, 2, 3]
        print("pyjs promises in threads test passed")

    # A thread without JSPI (switched off in the thread's worker; last, since
    # the worker stays that way): JavaScript and asyncio work, waiting for a
    # promise raises instead of waiting forever
    def without_jspi():
        pyjs.core._disable_jspi()
        assert not pyjs.jspi_enabled() and not pyjs.can_run_sync()
        assert js.Math.max(3, 7) == 7

        async def plain():
            await asyncio.sleep(0.01)
            return await asyncio.gather(asyncio.sleep(0.01, "a"), asyncio.to_thread(len, "bc"))

        assert asyncio.run(plain()) == ["a", 2]

        async def promise():
            await js.Promise.resolve(1)

        for wait in (lambda: asyncio.run(promise()), lambda: pyjs.run_sync(js.Promise.resolve(1))):
            try:
                wait()
            except RuntimeError as error:
                assert "JSPI" in str(error), error
            else:
                raise AssertionError("waited for a promise in a thread without JSPI")
        return True

    assert in_thread(without_jspi)
    print("pyjs threads without JSPI test passed")

print("pyjs smoke test passed")
