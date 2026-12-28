/* Finds the roots of polynomials whose roots are known, with both algorithms.
 *
 * Linked with -Wl,--wrap=pthread_create: every thread the library starts goes
 * through __wrap_pthread_create below. It counts them, and with `limit` it
 * refuses them, like a kernel whose pool of threads is used up. */
#include <errno.h>
#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <mps/mps.h>

#define CHECK(cond)                                                   \
  do {                                                                \
    if (!(cond)) {                                                    \
      fprintf (stderr, "line %d: failed: %s\n", __LINE__, #cond);     \
      exit (1);                                                       \
    }                                                                 \
  } while (0)

static int limit;
static int started;

int __real_pthread_create (pthread_t *, const pthread_attr_t *, void *(*)(void *), void *);

int
__wrap_pthread_create (pthread_t * t, const pthread_attr_t * a, void *(*f)(void *), void * arg)
{
  if (started >= limit)
    return EAGAIN;
  int err = __real_pthread_create (t, a, f, arg);
  if (err == 0)
    started++;
  return err;
}

/* Every expected root is found, to 1e-9 */
static void
solve (const char * poly, int n, const double (*expected)[2], mps_algorithm algorithm)
{
  mps_context * ctx = mps_context_new ();
  mps_polynomial * p = mps_parse_inline_poly_from_string (ctx, poly);
  CHECK (p != NULL);
  mps_context_set_input_poly (ctx, p);
  mps_context_select_algorithm (ctx, algorithm);
  mps_context_set_output_goal (ctx, MPS_OUTPUT_GOAL_APPROXIMATE);
  mps_context_set_output_prec (ctx, 53);
  mps_mpsolve (ctx);
  CHECK (!mps_context_has_errors (ctx));
  CHECK (mps_context_get_degree (ctx) == n);

  cplx_t * roots = NULL;
  double * radius = NULL;
  mps_context_get_roots_d (ctx, &roots, &radius);
  for (int i = 0; i < n; i++)
    {
      double best = INFINITY;
      for (int j = 0; j < n; j++)
        best = fmin (best, hypot (cplx_Re (roots[j]) - expected[i][0],
                                  cplx_Im (roots[j]) - expected[i][1]));
      if (best > 1e-9)
        {
          fprintf (stderr, "%s: root %d is off by %g\n", poly, i, best);
          exit (1);
        }
    }
  free (roots);
  free (radius);
  mps_polynomial_free (ctx, p);
  mps_context_free (ctx);
}

static void
solve_all (void)
{
  const mps_algorithm algorithms[] = { MPS_ALGORITHM_STANDARD_MPSOLVE, MPS_ALGORITHM_SECULAR_GA };
  double unity[40][2], integers[12][2];

  for (int i = 0; i < 40; i++)
    {
      unity[i][0] = cos (2 * M_PI * i / 40);
      unity[i][1] = sin (2 * M_PI * i / 40);
    }
  for (int i = 0; i < 12; i++)
    {
      integers[i][0] = i + 1;
      integers[i][1] = 0;
    }

  for (int a = 0; a < 2; a++)
    {
      solve ("x^40 - 1", 40, unity, algorithms[a]);
      /* badly conditioned: needs multiprecision (gmp) */
      solve ("(x-1)*(x-2)*(x-3)*(x-4)*(x-5)*(x-6)*(x-7)*(x-8)*(x-9)*(x-10)*(x-11)*(x-12)",
             12, integers, algorithms[a]);
    }
}

int
main (void)
{
  /* 4 contexts are made one after the other, each gives its threads back */
  limit = 1000000;
  solve_all ();
  printf ("threads started: %d\n", started);
#ifdef __EMSCRIPTEN_PTHREADS__
  CHECK (started >= 4 * 2);
#else
  CHECK (started == 0);
#endif

  /* only some of the threads, one, or none can be started */
  for (int allowed = 3; allowed >= 0; allowed--)
    {
      limit = allowed;
      started = 0;
      solve_all ();
#ifdef __EMSCRIPTEN_PTHREADS__
      CHECK (started == allowed);
#endif
    }

  printf ("mpsolve test passed\n");
  return 0;
}
