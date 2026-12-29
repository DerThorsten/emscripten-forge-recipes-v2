"""Run files with Macaulay2 code in headless Chromium, in a worker as the page.

Usage: python browser_test.py <bin/macaulay2> <file.m2>...
"""

import asyncio
import http.server
import pathlib
import sys
import threading

from playwright.async_api import async_playwright

PROGRAM = pathlib.Path(sys.argv[1]).resolve()
HERE = pathlib.Path(__file__).resolve().parent


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        folder, name = path.split("?")[0].strip("/").split("/")
        return str({"program": PROGRAM, "tests": HERE}[folder] / name)

    def end_headers(self):
        # cross-origin isolation: needed for SharedArrayBuffer (threads flavor)
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()

    def log_message(self, *args):
        pass


RUN = """(name) => new Promise((done) => {
  const output = [];
  const worker = new Worker('/tests/browser_worker.js');
  worker.onmessage = ({ data }) => {
    if (typeof data === 'string') output.push(data);
    else done([data.status, output.join('\\n')]);
  };
  worker.onerror = (event) => done([-1, output.join('\\n') + '\\n' + event.message]);
  worker.postMessage(name);
})"""


async def main(files):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    failed = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for name in files:
            page = await browser.new_page()
            await page.goto(f"http://127.0.0.1:{server.server_address[1]}/tests/browser_test.html")
            try:
                status, output = await asyncio.wait_for(page.evaluate(RUN, name), 600)
            except asyncio.TimeoutError:
                status, output = "no end", ""
            ok = status == 0 and "all checks passed" in output
            print(f"{name} in Chromium: {'ok' if ok else 'FAILED'}", flush=True)
            if not ok:
                failed += 1
                print(f"exit code {status}\n{output[-4000:]}", flush=True)
            await page.close()
        await browser.close()
    server.shutdown()
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[2:])))
