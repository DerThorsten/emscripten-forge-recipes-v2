// Kernel with threads only (see build.sh). xeus links its kernels with
// EXIT_RUNTIME=1: emscripten then ends the program (destructors of all global
// objects, all threads stopped) after the first call that reaches the main
// thread from its event loop while nothing keeps the runtime alive. A thread
// that ends detached (std::async) or writes to std::cout is such a call. A
// kernel never ends on its own.
if (!ENVIRONMENT_IS_PTHREAD) {
  runtimeKeepalivePush();
}
