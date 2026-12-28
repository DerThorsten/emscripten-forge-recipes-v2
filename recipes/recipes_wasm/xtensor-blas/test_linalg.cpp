// Calls BLAS and LAPACK through xtensor-blas. wasm checks the signature of every
// call into libopenblas.so: a wrong return type or a missing argument (the
// hidden lengths of Fortran strings) ends the program.
#include <complex>
#include <cstdlib>
#include <iostream>

#include <xtensor/containers/xarray.hpp>
#include <xtensor/core/xmath.hpp>
#include <xtensor/misc/xcomplex.hpp>
#include <xtensor-blas/xlinalg.hpp>

template <class A, class B>
void check(const char* name, const A& a, const B& b)
{
    if (!xt::allclose(a, b, 1e-4, 1e-4))
    {
        std::cerr << name << ": wrong result\n" << a << "\nexpected\n" << b << std::endl;
        std::exit(1);
    }
    std::cout << name << ": ok" << std::endl;
}

template <class T>
void test_real()
{
    using matrix = xt::xarray<T, xt::layout_type::column_major>;
    matrix a = {{4, 1, 2}, {1, 5, 3}, {2, 3, 6}};  // symmetric, positive definite
    matrix b = {{1, 2}, {3, 4}, {5, 7}};
    matrix ab = {{17, 26}, {31, 43}, {41, 58}};
    matrix v = {1, 2, 3};
    matrix av = {12, 20, 26};

    check("dot (gemm)", xt::linalg::dot(a, b), ab);
    check("dot (gemv)", xt::linalg::dot(a, v), av);
    check("solve (gesv)", xt::linalg::solve(a, ab), b);
    check("inv (getrf, getri)", xt::linalg::dot(a, xt::linalg::inv(a)), xt::eye<T>(3));

    auto l = xt::linalg::cholesky(a);
    check("cholesky (potrf)", xt::linalg::dot(l, xt::transpose(l)), a);
    check("solve_cholesky (potrs)", xt::linalg::solve_cholesky(l, av), v);
    check("solve_triangular (trtrs)", xt::linalg::dot(l, xt::linalg::solve_triangular(l, av)), av);

    auto [q, r] = xt::linalg::qr(a);
    check("qr (geqrf, orgqr)", xt::linalg::dot(q, r), a);

    auto [u, s, vt] = xt::linalg::svd(a);
    check("svd (gesdd)", xt::linalg::dot(u, xt::linalg::dot(xt::diag(s), vt)), a);

    auto [w, x] = xt::linalg::eigh(a);
    check("eigh (syevd)", xt::linalg::dot(a, x), w * x);
    matrix one = xt::eye<T>(3);
    check("eigh (sygvd)", xt::linalg::eigvalsh(a), std::get<0>(xt::linalg::eigh(a, one)));

    auto eig = xt::linalg::eig(a);
    xt::xarray<std::complex<T>, xt::layout_type::column_major> ac = a;
    check("eig (geev)", xt::linalg::dot(ac, std::get<1>(eig)), std::get<0>(eig) * std::get<1>(eig));

    check("lstsq (gelsd)", std::get<0>(xt::linalg::lstsq(a, ab)), b);
}

template <class T>
void test_complex()
{
    using namespace std::complex_literals;
    using value = std::complex<T>;
    using matrix = xt::xarray<value, xt::layout_type::column_major>;
    matrix a = {{value(4, 0), value(1, 2)}, {value(1, -2), value(5, 0)}};  // hermitian
    matrix b = {{value(1, 1), value(2, 0)}, {value(2, -1), value(1, 0)}};
    matrix ab = {{value(8, 7), value(9, 2)}, {value(13, -6), value(7, -4)}};

    check("complex dot (gemm)", xt::linalg::dot(a, b), ab);
    check("complex solve (gesv)", xt::linalg::solve(a, ab), b);

    auto [u, s, vt] = xt::linalg::svd(a);
    matrix sigma = xt::diag(s);
    check("complex svd (gesdd)", xt::linalg::dot(u, xt::linalg::dot(sigma, vt)), a);

    auto [w, x] = xt::linalg::eigh(a);
    check("complex eigh (heevd)", xt::linalg::dot(a, x), w * x);

    auto [lambda, y] = xt::linalg::eig(a);
    check("complex eig (geev)", xt::linalg::dot(a, y), lambda * y);
}

int main()
{
    test_real<double>();
    test_real<float>();
    test_complex<double>();
    test_complex<float>();
    return 0;
}
