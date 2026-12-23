#include <stdio.h>
#include <gf2x.h>

int main(void) {
    /* (x + 1)^2 = x^2 + 1 */
    unsigned long a[1] = {3}, c[2] = {9, 9};
    gf2x_mul(c, a, 1, a, 1);
    if (c[0] != 5 || c[1] != 0) {
        fprintf(stderr, "(x+1)^2: got %lu %lu\n", c[0], c[1]);
        return 1;
    }

    /* two words: (y + 1)^2 = y^2 + 1 for y = x^(bits per word) */
    unsigned long b[2] = {1, 1}, d[4] = {9, 9, 9, 9};
    gf2x_mul(d, b, 2, b, 2);
    if (d[0] != 1 || d[1] != 0 || d[2] != 1 || d[3] != 0) {
        fprintf(stderr, "(y+1)^2: got %lu %lu %lu %lu\n", d[0], d[1], d[2], d[3]);
        return 1;
    }

    printf("gf2x test passed\n");
    return 0;
}
