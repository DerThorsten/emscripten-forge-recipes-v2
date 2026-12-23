// The three largest eigenvalues of diag(1, ..., 100), through arpack's C
// interface (as TESTS/icb_arpack_c.c of the source).
#include <math.h>
#include <stdio.h>

#include "arpack/arpack.h"

#define N 100
#define NEV 3
#define NCV (2 * NEV + 1)

int main(void) {
    a_int ido = 0, info = 0, iparam[11] = {0}, ipntr[11] = {0}, select[NCV];
    a_int lworkl = 3 * NCV * NCV + 6 * NCV;
    static double resid[N], V[NCV * N], workd[3 * N], workl[3 * NCV * NCV + 6 * NCV];
    static double d[NEV + 1], z[(N + 1) * (NEV + 1)];
    double tol = 1e-10, sigma = 0;

    iparam[0] = 1;
    iparam[2] = 10 * N;
    iparam[3] = 1;
    iparam[6] = 1;

    dsaupd_c(&ido, "I", N, "LM", NEV, tol, resid, NCV, V, N, iparam, ipntr, workd, workl, lworkl, &info);
    while (ido == 1 || ido == -1) {
        for (int k = 0; k < N; k++) workd[ipntr[1] + k - 1] = (k + 1.0) * workd[ipntr[0] + k - 1];
        dsaupd_c(&ido, "I", N, "LM", NEV, tol, resid, NCV, V, N, iparam, ipntr, workd, workl, lworkl, &info);
    }
    if (info < 0 || iparam[4] != NEV) {
        printf("dsaupd: info=%d, converged=%d\n", (int)info, (int)iparam[4]);
        return 1;
    }

    dseupd_c(0, "A", select, d, z, N + 1, sigma, "I", N, "LM", NEV, tol, resid, NCV, V, N, iparam, ipntr, workd, workl, lworkl, &info);
    if (info < 0) {
        printf("dseupd: info=%d\n", (int)info);
        return 2;
    }
    printf("eigenvalues: %g %g %g\n", d[0], d[1], d[2]);
    for (int i = 0; i < NEV; i++)
        if (fabs(d[i] - (N - NEV + 1 + i)) > 1e-8) return 3;
    printf("ok\n");
    return 0;
}
