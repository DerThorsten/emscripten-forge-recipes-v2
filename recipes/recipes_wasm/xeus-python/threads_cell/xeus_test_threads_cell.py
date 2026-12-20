# run as one notebook cell: threads whose work ends after the kernel is back
# in its event loop (the kernel must not keep the GIL while it waits there)
import asyncio
import sys
import time

if getattr(sys._emscripten_info, "pthreads", False):

    def sleep_then_read():
        time.sleep(0.3)
        with open(asyncio.__file__) as f:
            return len(f.read()) > 0

    assert await asyncio.wait_for(asyncio.to_thread(sleep_then_read), 20)

    # the first use of an extension module (python-cjkcodecs), in a thread
    encoded = await asyncio.wait_for(asyncio.to_thread("日本".encode, "euc_jp"), 20)
    assert encoded.decode("euc_jp") == "日本"

# JSPI (waiting for JavaScript without `await`), wherever the browser / node
# has it, also in the kernel with threads: python must use the wasm-gc call
# trampoline there (python patch 0019) and pyjs must not switch JSPI off
import pyjs

if pyjs.js.Function("return typeof WebAssembly.Suspending === 'function'")():
    assert pyjs.can_run_sync()
    assert pyjs.run_sync(asyncio.sleep(0.05, "slept")) == "slept"
    print("jspi works")

# JavaScript in a thread: each thread has JavaScript objects of its own, and
# with JSPI it can wait for promises (pyjs >= 7.0.0 build 12 and
# emscripten-core build 13, patch 0014)
if getattr(sys._emscripten_info, "pthreads", False):
    later = "return new Promise((resolve) => setTimeout(() => resolve(value), 20));"

    def js_in_thread():
        assert pyjs.js.Math.max(3, 7) == 7
        if not pyjs.jspi_enabled():
            return "no jspi"
        assert pyjs.run_sync(pyjs.js.Function("value", later)(1)) == 1

        async def main():
            return await pyjs.js.Function("value", later)(2)

        return asyncio.run(main())

    assert await asyncio.wait_for(asyncio.to_thread(js_in_thread), 20) in (2, "no jspi")
    print("javascript in threads works")

print("threads cell done")
