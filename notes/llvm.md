# llvm

## Changes

- **llvm**: the test of `llvm-static` refused to be compiled with
  `-pthread` (`#error`), which the pthreads flavor always does. LLVM itself
  stays without threads (`LLVM_ENABLE_THREADS=OFF`) in both flavors; the
  test still asserts that.
- **llvm**: `llvm-static` installs its license into
  `share/licenses/llvm-static`, so that packages linked with it can ship it.
