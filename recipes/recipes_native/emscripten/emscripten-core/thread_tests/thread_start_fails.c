// Patch 0021: a thread start that fails does not keep the memory of the
// thread. In the browser a fixed pool (-sPTHREAD_POOL_SIZE_STRICT=2) runs out
// of workers; node makes workers on demand, so the pool is emptied by hand.
#include <emscripten.h>
#include <errno.h>
#include <malloc.h>
#include <pthread.h>
#include <stdio.h>

static void* nothing(void* arg) { return arg; }

int main(void) {
  pthread_attr_t attr;
  pthread_attr_init(&attr);
  pthread_attr_setstacksize(&attr, 8 * 1024 * 1024);

  // a thread that starts and ends: its memory comes back
  pthread_t started;
  if (pthread_create(&started, &attr, nothing, NULL) != 0) {
    printf("FAIL: the first thread did not start\n");
    return 1;
  }
  pthread_join(started, NULL);

  // from here on no worker is free
  EM_ASM({ PThread.getNewWorker = () => undefined; });

  size_t before = mallinfo().uordblks;
  for (int i = 0; i < 200; i++) {
    pthread_t thread;
    int result = pthread_create(&thread, &attr, nothing, NULL);
    if (result != EAGAIN) {
      printf("FAIL: pthread_create returned %d, not EAGAIN\n", result);
      return 1;
    }
  }
  size_t after = mallinfo().uordblks;
  if (after > before + 65536) {
    printf("FAIL: 200 failed thread starts keep %zu bytes\n", after - before);
    return 1;
  }
  printf("PASS: 200 failed thread starts keep no memory\n");
  return 0;
}
