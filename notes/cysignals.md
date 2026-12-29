# cysignals

## Upstream

- [ ] **cysignals**: `sig_on` without the trampoline on emscripten.

## Changes

- **cysignals** (1.13.1): a signal inside `sig_on()` ended the runtime with
  an uncaught `WebAssembly.Exception`: the old patch 0003 skips the
  trampoline setup, but the handlers still jumped to it. That includes
  `sig_error()`, which the error callbacks of PARI and NTL use. New patch
  `0004-emscripten-jump-to-sig_on-without-the-trampoline.patch` jumps to
  `sig_on()` directly (to be sent upstream). The test was `import cysignals`
  only; it now runs `sig_on`/`sig_off`, `sig_retry`, `sig_check` and
  `sig_error`. `python` added to host, `ninja` to build, `PIP_ARGS` used.
  Limits that stay on this platform: there is no asynchronous signal (Ctrl-C
  does not interrupt a `sig_on()` block), and `abort()` or a WebAssembly
  trap (null pointer, stack overflow) is not caught: it ends the runtime.
