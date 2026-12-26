/* Runs `run` of test.c: linked in (-DSTATIC), or from the shared library
 * given as the first argument. */
#include <stdio.h>
#ifdef STATIC
int run(void);
#else
#include <dlfcn.h>
#endif

int main(int argc, char **argv) {
#ifndef STATIC
  void *lib = argc > 1 ? dlopen(argv[1], RTLD_NOW) : NULL;
  if (!lib) {
    printf("dlopen failed: %s\n", dlerror());
    return 1;
  }
  int (*run)(void) = (int (*)(void))dlsym(lib, "run");
  if (!run) {
    printf("dlsym failed: %s\n", dlerror());
    return 1;
  }
#endif
  int fails = run();
  printf("%d check(s) failed\n", fails);
  return fails != 0;
}
