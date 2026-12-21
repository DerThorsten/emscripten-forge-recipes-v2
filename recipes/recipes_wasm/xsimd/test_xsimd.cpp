#include <cstdio>
#include <vector>
#include <xsimd/xsimd.hpp>

int main() {
    using batch = xsimd::batch<float>;
    std::printf("arch: %s, batch size: %d\n", batch::arch_type::name(), int(batch::size));

    std::vector<float> a(64), b(64), c(64);
    for (int i = 0; i < 64; ++i) { a[i] = float(i); b[i] = 2.0f * i; }
    for (std::size_t i = 0; i < a.size(); i += batch::size) {
        auto r = xsimd::load_unaligned(&a[i]) + xsimd::load_unaligned(&b[i]);
        r.store_unaligned(&c[i]);
    }
    for (int i = 0; i < 64; ++i) {
        if (c[i] != 3.0f * i) { std::printf("wrong at %d: %g\n", i, c[i]); return 1; }
    }
    float s = xsimd::reduce_add(xsimd::load_unaligned(&a[0]));
    float expected = 0;
    for (std::size_t i = 0; i < batch::size; ++i) expected += a[i];
    if (s != expected) { std::printf("reduce_add %g != %g\n", s, expected); return 1; }
    std::printf("xsimd ok\n");
    return 0;
}
