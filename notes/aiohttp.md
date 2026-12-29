# aiohttp

## Changes

- **aiohttp**: patch `0001`: llhttp's code path for a standalone wasm module
  (callbacks imported from JavaScript, `wasm_on_message_begin`, ...) is off
  on emscripten; loading `_http_parser` with all symbols bound failed with
  "undefined symbol". C compiler, `pip`, `setuptools`, `pkgconfig` in build
  (no downloads from PyPI), `python` in host and run. The test checks that
  the compiled parser and writer are the ones in use.
