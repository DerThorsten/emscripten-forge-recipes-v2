// Cells for xeus-tester (--shim split-cells). A cell fails when it writes to
// stderr. The header loads libsymengine.so into the kernel; the first cell
// uses it at once, so the library is loaded only while that cell runs.
#include <iostream>
#include <symengine/expression.h>
using SymEngine::Expression;
Expression x("x");
Expression ex = pow(x + sqrt(Expression(2)), 6);
Expression at_zero(const Expression& e) { return e.subs({{x.get_basic(), SymEngine::integer(0)}}); }
if (!(at_zero(ex) == Expression(8))) std::cerr << "subs is wrong" << std::endl;

// XEUS-TESTER NEW CELL
if (!(at_zero(expand(ex)) == Expression(8))) std::cerr << "expand is wrong" << std::endl;
if (!(at_zero(ex.diff(x)) == 24 * sqrt(Expression(2)))) std::cerr << "diff is wrong" << std::endl;
std::cout << "symengine in xeus-cpp: ok" << std::endl;

// XEUS-TESTER NEW CELL
// with threads: two threads use (and count the references to) the same expression
#ifdef __EMSCRIPTEN_PTHREADS__
#include <thread>
int wrong[2] = {0, 0};
void use_in_thread(int i)
{
    for (int n = 0; n < 200; ++n)
        if (!(at_zero(expand(ex)) == Expression(8))) ++wrong[i];
}
{
    std::thread first(use_in_thread, 0), second(use_in_thread, 1);
    first.join();
    second.join();
}
if (wrong[0] || wrong[1]) std::cerr << "expand in threads is wrong" << std::endl;
std::cout << "symengine in two threads: ok" << std::endl;
#endif
