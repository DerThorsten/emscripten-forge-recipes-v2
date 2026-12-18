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

print("threads cell done")
