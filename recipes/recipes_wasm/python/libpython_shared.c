// Linked into libpythonX.Y.so only (build.sh): what the static libpython gets
// from being part of the main module, where the C library is.
#include <errno.h>
#include <stdarg.h>

// Python/ceval.c reads musl's `hidden unsigned __default_guardsize`. A side
// module cannot import a hidden symbol of the main module's C library, so it
// gets its own copy (the value of DEFAULT_GUARD_SIZE in musl's
// pthread_impl.h, which nothing changes on emscripten).
__attribute__((visibility("hidden"))) unsigned __default_guardsize = 8192;

// Python/emscripten_syscalls.c replaces the syscall __syscall_ioctl with a C
// function that accepts FIOCLEX / FIONCLEX (emscripten's own returns EINVAL,
// and CPython then cannot open any file) and FIONBIO. In a static link the C
// library's ioctl() calls that function. Here the C library is in the main
// module and calls its own syscall, so the side module gets an ioctl() that
// calls CPython's; the calls inside libpython bind to this one. It is hidden:
// the rest of the program keeps the C library's ioctl().
// (The syscall is variadic, as the C library declares it: the function gets a
// pointer to the arguments after `request`.)
int __syscall_ioctl(int fd, int request, ...);

__attribute__((visibility("hidden"))) int
ioctl(int fd, int request, ...)
{
    va_list ap;
    va_start(ap, request);
    void *arg = va_arg(ap, void *);
    va_end(ap);
    int r = __syscall_ioctl(fd, request, arg);
    if (r < 0) {
        errno = -r;
        return -1;
    }
    return r;
}
