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
    print("pyjs thread test passed")

print("pyjs smoke test passed")
