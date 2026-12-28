// A matrix product (fully connected operator) with and without a thread pool,
// also when fewer threads can be started than the pool asks for.
#include <pthreadpool.h>
#include <xnnpack.h>

#include <atomic>
#include <cerrno>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <pthread.h>
#include <vector>

#define CHECK(x) \
    if (!(x)) { \
        std::printf("line %d: failed: %s\n", __LINE__, #x); \
        std::exit(1); \
    }

// linked with --wrap=pthread_create
static int started = 0;
static int limit = 0;
extern "C" int __real_pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*);
extern "C" int __wrap_pthread_create(pthread_t* t, const pthread_attr_t* a, void* (*f)(void*), void* arg) {
    if (started >= limit) return EAGAIN;
    int error = __real_pthread_create(t, a, f, arg);
    if (error == 0) started++;
    return error;
}

static const size_t BATCH = 500, IN = 40, OUT = 30;

// Small integers, so that the result is exact whatever the order of the sums
static float kernel(size_t o, size_t i) { return float(int((o * 7 + i * 3) % 11) - 5); }
static float input(size_t b, size_t i) { return float(int((b * 5 + i) % 13) - 6); }

static void test_product(pthreadpool_t pool) {
    std::vector<float> k(OUT * IN), bias(OUT), out(BATCH * OUT);
    std::vector<float> in(BATCH * IN + XNN_EXTRA_BYTES / sizeof(float));
    for (size_t o = 0; o < OUT; o++) {
        bias[o] = float(o);
        for (size_t i = 0; i < IN; i++) k[o * IN + i] = kernel(o, i);
    }
    for (size_t b = 0; b < BATCH; b++)
        for (size_t i = 0; i < IN; i++) in[b * IN + i] = input(b, i);

    xnn_operator_t op = nullptr;
    CHECK(xnn_create_fully_connected_nc_f32(IN, OUT, IN, OUT, k.data(), bias.data(), -INFINITY,
                                            INFINITY, 0, nullptr, &op) == xnn_status_success);
    CHECK(xnn_reshape_fully_connected_nc_f32(op, BATCH, pool) == xnn_status_success);
    CHECK(xnn_setup_fully_connected_nc_f32(op, in.data(), out.data()) == xnn_status_success);
    CHECK(xnn_run_operator(op, pool) == xnn_status_success);
    CHECK(xnn_delete_operator(op) == xnn_status_success);

    for (size_t b = 0; b < BATCH; b++)
        for (size_t o = 0; o < OUT; o++) {
            float expected = float(o);
            for (size_t i = 0; i < IN; i++) expected += kernel(o, i) * input(b, i);
            CHECK(out[b * OUT + o] == expected);
        }
}

// Every thread of the pool gets one item and waits in it for the others: this
// only ends if they all run at the same time.
struct Meeting {
    size_t size;
    std::atomic<size_t> arrived{0};
};
static void meet(void* context, size_t) {
    Meeting* m = static_cast<Meeting*>(context);
    m->arrived++;
    while (m->arrived < m->size) {
    }
}

int main() {
    CHECK(xnn_initialize(nullptr) == xnn_status_success);
    test_product(nullptr);

#ifdef __EMSCRIPTEN_PTHREADS__
    // a pool of 4 is the caller and 3 threads
    for (int allowed = 3; allowed >= 0; allowed--) {
        started = 0;
        limit = allowed;
        pthreadpool_t pool = pthreadpool_create(4);
        CHECK(pool != nullptr);
        CHECK(started == allowed);
        CHECK(pthreadpool_get_threads_count(pool) == size_t(allowed) + 1);
        Meeting m;
        m.size = size_t(allowed) + 1;
        pthreadpool_parallelize_1d(pool, meet, &m, m.size, 0);
        for (int i = 0; i < 20; i++) test_product(pool);
        pthreadpool_destroy(pool);
        std::printf("pool with %d threads: ok\n", allowed + 1);
    }
#else
    limit = 100;
    pthreadpool_t pool = pthreadpool_create(4);
    CHECK(pthreadpool_get_threads_count(pool) == 1);
    test_product(pool);
    pthreadpool_destroy(pool);
    CHECK(started == 0);
#endif

    CHECK(xnn_deinitialize() == xnn_status_success);
    std::printf("xnnpack test passed\n");
}
