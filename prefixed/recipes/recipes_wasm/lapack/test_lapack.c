// Solve a 3x3 system with LAPACK (dgesv) and check it with BLAS (dgemv, ddot).
#include <math.h>
#include <stdio.h>

void dgesv_(int *n, int *nrhs, double *a, int *lda, int *ipiv, double *b, int *ldb, int *info);
void dgemv_(const char *trans, int *m, int *n, double *alpha, double *a, int *lda, double *x,
            int *incx, double *beta, double *y, int *incy, size_t trans_len);
double ddot_(int *n, double *x, int *incx, double *y, int *incy);

int main(void) {
    // column-major
    double a[9] = {4, 2, 1, 2, 5, 3, 1, 3, 6};
    double lu[9];
    double b[3] = {7, 10, 10};  // a * (1, 1, 1)
    double x[3], r[3] = {0, 0, 0};
    int n = 3, one = 1, ipiv[3], info = -1;
    double alpha = 1.0, beta = 0.0;

    for (int i = 0; i < 9; i++) lu[i] = a[i];
    for (int i = 0; i < 3; i++) x[i] = b[i];
    dgesv_(&n, &one, lu, &n, ipiv, x, &n, &info);
    printf("dgesv info=%d x=(%g, %g, %g)\n", info, x[0], x[1], x[2]);
    if (info != 0) return 1;
    for (int i = 0; i < 3; i++)
        if (fabs(x[i] - 1.0) > 1e-12) return 2;

    dgemv_("N", &n, &n, &alpha, a, &n, x, &one, &beta, r, &one, 1);
    for (int i = 0; i < 3; i++)
        if (fabs(r[i] - b[i]) > 1e-12) return 3;

    if (fabs(ddot_(&n, b, &one, x, &one) - 27.0) > 1e-12) return 4;
    printf("ok\n");
    return 0;
}
