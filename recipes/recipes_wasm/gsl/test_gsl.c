#include <math.h>
#include <stdio.h>
#include <gsl/gsl_blas.h>
#include <gsl/gsl_cdf.h>
#include <gsl/gsl_integration.h>
#include <gsl/gsl_sf_bessel.h>

static double f(double x, void *params) { (void)params; return x * x; }

int main(void) {
    /* special function */
    double j0 = gsl_sf_bessel_J0(5.0);
    if (fabs(j0 - (-0.17759677131433830)) > 1e-12) { printf("J0 %g\n", j0); return 1; }

    /* distribution */
    double p = gsl_cdf_ugaussian_P(0.0);
    if (fabs(p - 0.5) > 1e-15) { printf("cdf %g\n", p); return 1; }

    /* integration of x^2 on [0, 3] = 9 */
    gsl_integration_workspace *w = gsl_integration_workspace_alloc(100);
    gsl_function F = {&f, NULL};
    double result, error;
    gsl_integration_qags(&F, 0, 3, 0, 1e-10, 100, w, &result, &error);
    gsl_integration_workspace_free(w);
    if (fabs(result - 9.0) > 1e-9) { printf("integral %g\n", result); return 1; }

    /* BLAS (libgslcblas): dot product */
    double a[] = {1, 2, 3}, b[] = {4, 5, 6};
    gsl_vector_view va = gsl_vector_view_array(a, 3);
    gsl_vector_view vb = gsl_vector_view_array(b, 3);
    double dot;
    gsl_blas_ddot(&va.vector, &vb.vector, &dot);
    if (dot != 32.0) { printf("dot %g\n", dot); return 1; }

    printf("gsl ok\n");
    return 0;
}
