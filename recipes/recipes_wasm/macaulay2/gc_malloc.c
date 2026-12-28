/* The part of libgc's interface that Macaulay2 uses, without a collector.
 *
 * A collector has to find the pointers that are in local variables, and
 * WebAssembly does not let a program read those: libgc could only be linked
 * with its collection switched off. It is also not safe to call from several
 * threads as it is built for emscripten. With the same result (memory is freed
 * only where Macaulay2 frees it itself), malloc is thread-safe and can use
 * freed memory again for any size.
 *
 * Finalizers never run. */
#include <gc/gc.h>
#include <gc/gc_version.h>
#include <malloc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void GC_init(void) {}
void GC_gcollect(void) {}
int GC_expand_hp(size_t n) { return 1; }
void GC_start_performance_measurement(void) {}
unsigned long GC_get_full_gc_total_time(void) { return 0; }
GC_word GC_get_free_space_divisor(void) { return 0; }
void GC_ignore_warn_proc(char *msg, GC_word arg) {}
void GC_set_warn_proc(GC_warn_proc p) {}
size_t GC_get_heap_size(void) { return mallinfo().arena; }

unsigned GC_get_version(void) {
  return ((unsigned)GC_VERSION_MAJOR << 16) | (GC_VERSION_MINOR << 8) |
         GC_VERSION_MICRO;
}

size_t GC_get_prof_stats(struct GC_prof_stats_s *stats, size_t size) {
  struct GC_prof_stats_s all;
  memset(&all, 0, sizeof all);
  all.heapsize_full = GC_get_heap_size();
  memcpy(stats, &all, size < sizeof all ? size : sizeof all);
  return size < sizeof all ? size : sizeof all;
}

void *GC_call_with_alloc_lock(GC_fn_type fn, void *data) { return fn(data); }

void GC_abort_on_oom(void) {
  fputs("out of memory\n", stderr);
  abort();
}

/* libgc clears what may contain pointers */
void *GC_malloc(size_t n) { return calloc(1, n); }
void *GC_malloc_uncollectable(size_t n) { return calloc(1, n); }
void *GC_malloc_ignore_off_page(size_t n) { return calloc(1, n); }
void *GC_malloc_atomic(size_t n) { return malloc(n); }
void *GC_malloc_atomic_uncollectable(size_t n) { return malloc(n); }
void *GC_malloc_atomic_ignore_off_page(size_t n) { return malloc(n); }

void *GC_realloc(void *p, size_t n) {
  size_t old = p ? malloc_usable_size(p) : 0;
  char *q = realloc(p, n);
  if (q && n > old) memset(q + old, 0, n - old);
  return q;
}

void GC_free(void *p) { free(p); }

/* "Not on the collected heap": nothing gets a finalizer */
void *GC_base(void *p) { return NULL; }
void *GC_is_visible(void *p) { return p; }

void GC_register_finalizer(void *obj, GC_finalization_proc fn, void *data,
                           GC_finalization_proc *old_fn, void **old_data) {
  if (old_fn) *old_fn = 0;
  if (old_data) *old_data = NULL;
}

void GC_register_finalizer_ignore_self(void *obj, GC_finalization_proc fn,
                                       void *data, GC_finalization_proc *old_fn,
                                       void **old_data) {
  GC_register_finalizer(obj, fn, data, old_fn, old_data);
}
