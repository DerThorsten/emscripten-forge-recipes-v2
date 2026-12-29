// Counts primes with one thread and, with -DTHREADS, with two.
#include <primecount.hpp>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <pthread.h>

#define CHECK(condition)                                         \
    if (!(condition)) {                                          \
        std::printf("FAIL line %d: %s\n", __LINE__, #condition); \
        std::exit(1);                                            \
    }

static int started = 0, refused = 0;
static bool may_start = true;

#ifdef THREADS
extern "C" int __real_pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*);
extern "C" int __wrap_pthread_create(pthread_t* t, const pthread_attr_t* a, void* (*f)(void*), void* arg)
{
    if (!may_start) { // as with an empty pool
        ++refused;
        return EAGAIN;
    }
    int rc = __real_pthread_create(t, a, f, arg);
    if (rc == 0)
        ++started;
    return rc;
}
#endif

static void count()
{
    CHECK(primecount::pi(std::int64_t(1000)) == 168);
    CHECK(primecount::pi(std::int64_t(1000000000000)) == 37607912018);
    CHECK(primecount::nth_prime(std::int64_t(455052511)) == 9999999967);
}

int main()
{
    primecount::set_num_threads(1);
    count();
    CHECK(started == 0);

#ifdef THREADS
    // no free thread: the calling thread does all the work
    primecount::set_num_threads(2);
    CHECK(primecount::get_num_threads() == 2);
    may_start = false;
    count();
    CHECK(refused > 0);
    may_start = true;
    count();
    std::printf("%d thread(s) started\n", started);
    CHECK(started >= 1);
    // they are kept for the next calls
    int before = started;
    count();
    CHECK(started == before);
#endif
    std::printf("PASS\n");
}
