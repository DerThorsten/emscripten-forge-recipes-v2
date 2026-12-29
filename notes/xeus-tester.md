# xeus-tester

## Changes

- **xeus-tester** (build 3): the test server sends COOP / COEP headers; a
  kernel built with threads is only run in a worker in the browser (not in
  node, which has no web workers, and not on the page's main thread); a test
  file that does not finish in `XEUS_TESTER_TIMEOUT` seconds (300) fails
  with the page's console output instead of waiting forever.
