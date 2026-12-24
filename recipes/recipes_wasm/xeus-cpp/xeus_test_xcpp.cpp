// Cells for xeus-tester (--shim split-cells). A cell fails when it writes to
// stderr, so every check reports there.
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

int xeus_test_sum(const std::vector<int>& v)
{
    return std::accumulate(v.begin(), v.end(), 0);
}

// XEUS-TESTER NEW CELL
// a function of an earlier cell, the standard library, a value kept between cells
std::vector<int> xeus_test_values = {1, 2, 3, 4};
int xeus_test_total = xeus_test_sum(xeus_test_values);
if (xeus_test_total != 10) std::cerr << "sum is " << xeus_test_total << std::endl;

// XEUS-TESTER NEW CELL
// an exception thrown and caught in code compiled in the kernel
std::string xeus_test_caught()
{
    try
    {
        throw std::runtime_error("thrown in a cell");
    }
    catch (const std::exception& e)
    {
        return e.what();
    }
    return "nothing caught";
}

// XEUS-TESTER NEW CELL
if (xeus_test_caught() != "thrown in a cell") std::cerr << "exception: " << xeus_test_caught() << std::endl;

// XEUS-TESTER NEW CELL
// compiler-rt functions a cell takes from the kernel: 128-bit long double and
// integers (sleep_for converts its time through long double)
#include <chrono>
#include <thread>
long long xeus_test_seven = 7;
long double xeus_test_long_double = xeus_test_seven;
xeus_test_long_double = xeus_test_long_double * 3 / 2;
__int128 xeus_test_wide = xeus_test_seven;
xeus_test_wide = xeus_test_wide * xeus_test_wide / 5;
if ((double)xeus_test_long_double != 10.5 || (long long)xeus_test_wide != 9) std::cerr << "long double " << (double)xeus_test_long_double << ", __int128 " << (long long)xeus_test_wide << std::endl;
std::this_thread::sleep_for(std::chrono::milliseconds(10));

// XEUS-TESTER NEW CELL
// the pointer size of the platform the kernel was built for
#ifdef __wasm64__
if (sizeof(void*) != 8) std::cerr << "wasm64 with pointer size " << sizeof(void*) << std::endl;
#else
if (sizeof(void*) != 4) std::cerr << "wasm32 with pointer size " << sizeof(void*) << std::endl;
#endif
std::cout << "xeus-cpp: sum " << xeus_test_total << ", " << xeus_test_caught() << ", pointer size " << sizeof(void*) << std::endl;
