/* Calls through libffi: a plain call with structs, a variadic call and two
 * closures of one signature. `run` returns the number of failed checks. */
#include <ffi.h>
#include <stdarg.h>
#include <stdio.h>

#define CHECK(cond) \
  do { if (!(cond)) { printf("FAILED: %s\n", #cond); fails++; } } while (0)

typedef struct { int a; double b; } pair; /* passed by pointer */
typedef struct { float x; } one;          /* passed as its only field */

static double add(int a, double b, pair p, one o) {
  return a + b + p.a + p.b + o.x;
}

/* int, double, int, ... */
static double sum(int n, ...) {
  va_list ap;
  double s = 0;
  va_start(ap, n);
  for (int i = 0; i < n; i++) s += (i % 2 == 0) ? va_arg(ap, int) : va_arg(ap, double);
  va_end(ap);
  return s;
}

static void callback(ffi_cif *cif, void *ret, void **args, void *user) {
  *(ffi_arg *)ret = *(int *)args[0] * *(int *)user + (int)*(double *)args[1];
}

int run(void) {
  int fails = 0;
  double r = 0;

  ffi_type *pair_elements[] = {&ffi_type_sint, &ffi_type_double, NULL};
  ffi_type pair_type = {0, 0, FFI_TYPE_STRUCT, pair_elements};
  ffi_type *one_elements[] = {&ffi_type_float, NULL};
  ffi_type one_type = {0, 0, FFI_TYPE_STRUCT, one_elements};
  ffi_type *add_types[] = {&ffi_type_sint, &ffi_type_double, &pair_type, &one_type};
  ffi_cif add_cif;
  int a = 1;
  double b = 2.5;
  pair p = {3, 4.5};
  one o = {5.0f};
  void *add_values[] = {&a, &b, &p, &o};
  CHECK(ffi_prep_cif(&add_cif, FFI_DEFAULT_ABI, 4, &ffi_type_double, add_types) == FFI_OK);
  ffi_call(&add_cif, FFI_FN(add), &r, add_values);
  CHECK(r == 16.0);

  ffi_type *sum_types[] = {&ffi_type_sint, &ffi_type_sint, &ffi_type_double, &ffi_type_sint};
  ffi_cif sum_cif;
  int n = 3, v0 = 10, v2 = 20;
  double v1 = 0.5;
  void *sum_values[] = {&n, &v0, &v1, &v2};
  CHECK(ffi_prep_cif_var(&sum_cif, FFI_DEFAULT_ABI, 1, 4, &ffi_type_double, sum_types) == FFI_OK);
  ffi_call(&sum_cif, FFI_FN(sum), &r, sum_values);
  CHECK(r == 30.5);

  ffi_type *callback_types[] = {&ffi_type_sint, &ffi_type_double};
  ffi_cif callback_cif;
  int factors[] = {2, 3};
  CHECK(ffi_prep_cif(&callback_cif, FFI_DEFAULT_ABI, 2, &ffi_type_sint, callback_types) == FFI_OK);
  for (int k = 0; k < 2; k++) {
    void *code = NULL;
    ffi_closure *closure = ffi_closure_alloc(sizeof(ffi_closure), &code);
    if (closure && ffi_prep_closure_loc(closure, &callback_cif, callback, &factors[k], code) == FFI_OK) {
      CHECK(((int (*)(int, double))code)(7, 1.0) == 7 * factors[k] + 1);
      ffi_closure_free(closure);
    } else {
      CHECK(!"closure");
    }
  }
  return fails;
}
