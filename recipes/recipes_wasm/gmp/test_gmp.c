#include <stdio.h>
#include <gmp.h>

int main(void) {
    /* 2^100 * 3 - 1, and reading a number back with gmp_sscanf */
    mpz_t a, b;
    mpz_init(a);
    mpz_init(b);
    mpz_ui_pow_ui(a, 2, 100);
    mpz_mul_ui(a, a, 3);
    mpz_sub_ui(a, a, 1);

    int n = 0;
    if (gmp_sscanf("3802951800684688204490109616127 17", "%Zd %d", b, &n) != 2 ||
        mpz_cmp(a, b) != 0 || n != 17) {
        gmp_fprintf(stderr, "gmp test failed: %Zd %Zd %d\n", a, b, n);
        return 1;
    }
    printf("gmp test passed\n");
    return 0;
}
