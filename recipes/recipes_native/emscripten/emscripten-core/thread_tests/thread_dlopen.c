// Patch 0022: a thread loads a library that needs another one while two
// other threads wait and the main thread waits in join for the loading
// thread. Without the patch nothing comes back (run.sh stops it).
#include <dlfcn.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cond = PTHREAD_COND_INITIALIZER;
static int stop = 0;
static int waiting = 0;

static void* waiter(void* arg) {
  pthread_mutex_lock(&lock);
  waiting++;
  while (!stop) {
    pthread_cond_wait(&cond, &lock);
  }
  pthread_mutex_unlock(&lock);
  return NULL;
}

static void* loader(void* arg) {
  void* handle = dlopen("/lib/libneeds.so", RTLD_NOW | RTLD_GLOBAL);
  if (!handle) {
    printf("FAIL: dlopen: %s\n", dlerror());
    exit(1);
  }
  int (*value)(void) = (int (*)(void))dlsym(handle, "needs_value");
  if (!value || value() != 43) {
    printf("FAIL: needs_value\n");
    exit(1);
  }
  return NULL;
}

int main(void) {
  pthread_t waiters[2], loading;
  for (int i = 0; i < 2; i++) {
    pthread_create(&waiters[i], NULL, waiter, NULL);
  }
  // until both wait
  for (;;) {
    pthread_mutex_lock(&lock);
    int n = waiting;
    pthread_mutex_unlock(&lock);
    if (n == 2) break;
  }
  pthread_create(&loading, NULL, loader, NULL);
  pthread_join(loading, NULL);

  pthread_mutex_lock(&lock);
  stop = 1;
  pthread_cond_broadcast(&cond);
  pthread_mutex_unlock(&lock);
  for (int i = 0; i < 2; i++) {
    pthread_join(waiters[i], NULL);
  }
  printf("PASS: library loaded in a thread while two threads wait\n");
  return 0;
}
