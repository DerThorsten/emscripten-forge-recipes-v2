// The three largest eigenvalues of diag(1, ..., 100), with dsaupd / dseupd.
// The Fortran routines are called directly, with the lengths of the strings
// as hidden arguments at the end (as octave and igraph do). arpack's C
// interface (arpack.h) is not used: its functions have other signatures in
// the library than in the header.
#include <math.h>
#include <stddef.h>
#include <stdio.h>

void dsaupd_(int *ido, const char *bmat, int *n, const char *which, int *nev, double *tol, double *resid,
             int *ncv, double *v, int *ldv, int *iparam, int *ipntr, double *workd, double *workl,
             int *lworkl, int *info, size_t bmat_len, size_t which_len);
void dseupd_(int *rvec, const char *howmny, int *select, double *d, double *z, int *ldz, double *sigma,
             const char *bmat, int *n, const char *which, int *nev, double *tol, double *resid, int *ncv,
             double *v, int *ldv, int *iparam, int *ipntr, double *workd, double *workl, int *lworkl,
             int *info, size_t howmny_len, size_t bmat_len, size_t which_len);

#define N 100
#define NEV 3
#define NCV (2 * NEV + 1)

int main(void) {
    int ido = 0, info = 0, n = N, nev = NEV, ncv = NCV, ldv = N, ldz = N + 1, rvec = 0;
    int iparam[11] = {0}, ipntr[11] = {0}, select[NCV];
    int lworkl = 3 * NCV * NCV + 6 * NCV;
    static double resid[N], v[NCV * N], workd[3 * N], workl[3 * NCV * NCV + 6 * NCV];
    static double d[NEV + 1], z[(N + 1) * (NEV + 1)];
    double tol = 1e-10, sigma = 0;

    iparam[0] = 1;
    iparam[2] = 10 * N;
    iparam[3] = 1;
    iparam[6] = 1;

    for (;;) {
        dsaupd_(&ido, "I", &n, "LM", &nev, &tol, resid, &ncv, v, &ldv, iparam, ipntr, workd, workl,
                &lworkl, &info, 1, 2);
        if (ido != 1 && ido != -1) break;
        for (int k = 0; k < N; k++) workd[ipntr[1] + k - 1] = (k + 1.0) * workd[ipntr[0] + k - 1];
    }
    if (info < 0 || iparam[4] != NEV) {
        printf("dsaupd: info=%d, converged=%d\n", info, iparam[4]);
        return 1;
    }

    dseupd_(&rvec, "A", select, d, z, &ldz, &sigma, "I", &n, "LM", &nev, &tol, resid, &ncv, v, &ldv,
            iparam, ipntr, workd, workl, &lworkl, &info, 1, 1, 2);
    if (info < 0) {
        printf("dseupd: info=%d\n", info);
        return 2;
    }
    printf("eigenvalues: %g %g %g\n", d[0], d[1], d[2]);
    for (int i = 0; i < NEV; i++)
        if (fabs(d[i] - (N - NEV + 1 + i)) > 1e-8) return 3;
    printf("ok\n");
    return 0;
}
