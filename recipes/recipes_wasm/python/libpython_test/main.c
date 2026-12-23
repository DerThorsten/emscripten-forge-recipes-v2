// Test of the `libpython` package: a main module WITHOUT Python (built like
// R's: see run.sh) loads lib/libpythonX.Y.so with dlopen, looks the C API up
// with dlsym and runs Python scripts. This is what R's reticulate does.
// usage: main.js <libpython.so> <PYTHONHOME> <test.py>...
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// minimal declarations, as reticulate has its own (no Python.h)
struct method_def { const char *name; void *meth; int flags; const char *doc; };
#define METH_NOARGS 0x0004

static void *lib;
static void *(*py_long_from_long)(long);
static void (*py_inc_ref)(void *);
static void *py_none;

static void *sym(const char *name) {
    void *p = dlsym(lib, name);
    if (!p) {
        fprintf(stderr, "dlsym(%s) failed: %s\n", name, dlerror());
        exit(1);
    }
    return p;
}

// METH_NOARGS with the correct signature (self, args): returns None
static void *host_two_args(void *self, void *args) {
    py_inc_ref(py_none);
    return py_none;
}
// METH_NOARGS with one argument only: a call with a mismatched signature,
// which only works through CPython's call trampoline
static void *host_one_arg(void *self) {
    return py_long_from_long(42);
}
static struct method_def host_methods[] = {
    {"host_two_args", (void *)host_two_args, METH_NOARGS, NULL},
    {"host_one_arg", (void *)host_one_arg, METH_NOARGS, NULL},
};

static char *read_file(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) {
        fprintf(stderr, "cannot read %s\n", path);
        exit(1);
    }
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *buf = malloc(n + 1);
    fread(buf, 1, n, f);
    buf[n] = 0;
    fclose(f);
    return buf;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: main.js <libpython.so> <PYTHONHOME> <test.py>...\n");
        return 2;
    }
    setenv("PYTHONHOME", argv[2], 1);
    setenv("PYTHONDONTWRITEBYTECODE", "1", 1);

    lib = dlopen(argv[1], RTLD_NOW | RTLD_GLOBAL);
    if (!lib) {
        fprintf(stderr, "dlopen failed: %s\n", dlerror());
        return 1;
    }
    printf("[main] dlopen ok\n");

    void (*py_initialize)(void) = sym("Py_Initialize");
    int (*py_run)(const char *) = sym("PyRun_SimpleString");
    int (*py_finalize)(void) = sym("Py_FinalizeEx");
    void *(*cmethod_new)(struct method_def *, void *, void *, void *) = sym("PyCMethod_New");
    void *(*add_module)(const char *) = sym("PyImport_AddModule");
    int (*set_attr)(void *, const char *, void *) = sym("PyObject_SetAttrString");
    py_long_from_long = sym("PyLong_FromLong");
    py_inc_ref = sym("Py_IncRef");
    py_none = sym("_Py_NoneStruct");

    py_initialize();
    printf("[main] Py_Initialize ok\n");
    fflush(stdout);

    int failed = 0;

    // C functions of the main module become Python callables
    void *mainmod = add_module("__main__");
    set_attr(mainmod, "host_two_args", cmethod_new(&host_methods[0], NULL, NULL, NULL));
    set_attr(mainmod, "host_one_arg", cmethod_new(&host_methods[1], NULL, NULL, NULL));
    int rc = py_run("r = (host_two_args(), host_one_arg(), host_two_args() is None)\n"
                    "print('[main] host callbacks ->', r)\n"
                    "assert r == (None, 42, True)\n");
    printf("[main] callbacks into the main module -> %s\n", rc == 0 ? "PASSED" : "FAILED");
    failed += rc != 0;

    for (int i = 3; i < argc; ++i) {
        char *code = read_file(argv[i]);
        rc = py_run(code);
        py_run("import sys; sys.stdout.flush(); sys.stderr.flush()");
        printf("[main] %s -> %s\n", argv[i], rc == 0 ? "PASSED" : "FAILED");
        fflush(stdout);
        failed += rc != 0;
        free(code);
    }

    // The wasm-gc call trampoline must be in use, not the JS one (which
    // breaks JSPI): _PyRuntime.emscripten_trampoline is not 0. (node has
    // wasm-gc.)
    void *trampoline = NULL;
    memcpy(&trampoline, (char *)sym("_PyRuntime") + *(const int *)sym("_PyEM_EMSCRIPTEN_TRAMPOLINE_OFFSET"),
           sizeof(trampoline));
    printf("[main] wasm-gc call trampoline in use -> %s\n", trampoline ? "PASSED" : "FAILED");
    failed += trampoline == NULL;

    rc = py_finalize();
    printf("[main] Py_FinalizeEx -> %d\n", rc);
    printf("[main] failed tests: %d\n", failed);
    return failed || rc;
}
