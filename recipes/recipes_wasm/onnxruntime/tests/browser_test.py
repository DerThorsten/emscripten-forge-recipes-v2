"""Run test_ort_web (the CPU and the WebGPU provider) in headless Chromium.

Chromium has no GPU on a build machine: it is started with the software
implementation (SwiftShader), the way the pyjs test driver does it. Serves
the given directory (test_ort_web.{js,wasm,data}, browser_test.html) and
exits with code 0 only if main() returned 0 and the page had no error.

Usage: python browser_test.py <directory>
"""

import asyncio
import functools
import http.server
import sys
import threading

from playwright.async_api import async_playwright

TIMEOUT_S = 900
WEBGPU_SOFTWARE = [
    "--enable-unsafe-webgpu",
    "--enable-unsafe-swiftshader",
    "--use-angle=swiftshader",
    "--enable-features=Vulkan",
    "--use-vulkan=swiftshader",
]


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # cross-origin isolation: needed for SharedArrayBuffer (threads flavor)
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()

    def log_message(self, *args):
        pass


async def main(directory):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=directory))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    page_errors = []
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, args=WEBGPU_SOFTWARE)
            try:
                page = await browser.new_page()
                page.on("console", lambda msg: print(f"  [chromium] {msg.text}", flush=True))
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                await page.goto(f"http://127.0.0.1:{server.server_address[1]}/browser_test.html")
                await page.wait_for_function("() => window.ortTestResult !== undefined", timeout=TIMEOUT_S * 1000)
                result = await page.evaluate("() => window.ortTestResult")
            finally:
                await browser.close()
    finally:
        server.shutdown()
    for error in page_errors:
        print(f"PAGE ERROR {error}", flush=True)
    print(f"result: {result!r}", flush=True)
    return 0 if result == 0 and not page_errors else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1])))
