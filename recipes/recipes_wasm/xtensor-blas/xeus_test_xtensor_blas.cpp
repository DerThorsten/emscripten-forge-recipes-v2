// Cells for xeus-tester (--shim split-cells). A cell fails when it writes to
// stderr. The header loads libopenblas.so into the kernel.
#include <iostream>
#include <xtensor/containers/xarray.hpp>
#include <xtensor/core/xmath.hpp>
#include <xtensor-blas/xlinalg.hpp>

// XEUS-TESTER NEW CELL
xt::xarray<double> a = {{4, 1, 2}, {1, 5, 3}, {2, 3, 6}};
xt::xarray<double> b = {{1, 2}, {3, 4}, {5, 7}};
xt::xarray<double> ab = {{17, 26}, {31, 43}, {41, 58}};
if (!xt::allclose(xt::linalg::dot(a, b), ab)) std::cerr << "dot is wrong" << std::endl;

// XEUS-TESTER NEW CELL
if (!xt::allclose(xt::linalg::solve(a, ab), b)) std::cerr << "solve is wrong" << std::endl;

// XEUS-TESTER NEW CELL
auto l = xt::linalg::cholesky(a);
if (!xt::allclose(xt::linalg::dot(l, xt::transpose(l)), a)) std::cerr << "cholesky is wrong" << std::endl;
std::cout << "xtensor-blas in xeus-cpp: ok" << std::endl;

// XEUS-TESTER NEW CELL
// with threads: the library loaded in one thread is called from others
#ifdef __EMSCRIPTEN_PTHREADS__
#include <thread>
xt::xarray<double> in_thread[2];
void solve_in_thread(int i) { in_thread[i] = xt::linalg::solve(a, ab); }
{
    std::thread first(solve_in_thread, 0), second(solve_in_thread, 1);
    first.join();
    second.join();
}
if (!xt::allclose(in_thread[0], b) || !xt::allclose(in_thread[1], b)) std::cerr << "solve in a thread is wrong" << std::endl;
std::cout << "xtensor-blas in two threads: ok" << std::endl;
#endif
