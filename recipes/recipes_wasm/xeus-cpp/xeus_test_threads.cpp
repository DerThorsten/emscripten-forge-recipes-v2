// Cells for xeus-tester (--shim split-cells), only run in the kernel built
// with threads. A cell fails when it writes to stderr, so every check reports
// there; a deadlock fails through the tester's timeout.
#include <atomic>
#include <chrono>
#include <future>
#include <iostream>
#include <mutex>
#include <numeric>
#include <system_error>
#include <thread>
#include <vector>

std::atomic<int> xeus_test_counter{0};
std::vector<int> xeus_test_data(1000);

void xeus_test_count(int n)
{
    for (int i = 0; i < n; ++i) ++xeus_test_counter;
}

// XEUS-TESTER NEW CELL
// threads of a later cell run a function of an earlier cell
std::iota(xeus_test_data.begin(), xeus_test_data.end(), 1);
std::vector<std::thread> xeus_test_threads;
for (int i = 0; i < 4; ++i) xeus_test_threads.emplace_back(xeus_test_count, 10000);
for (auto& t : xeus_test_threads) t.join();
if (xeus_test_counter != 40000) std::cerr << "atomic counter is " << xeus_test_counter << std::endl;

// XEUS-TESTER NEW CELL
// std::async, on a value kept from an earlier cell
auto xeus_test_half = [](std::size_t from, std::size_t to) {
    return std::accumulate(xeus_test_data.begin() + from, xeus_test_data.begin() + to, 0L);
};
auto xeus_test_first = std::async(std::launch::async, xeus_test_half, 0, 500);
auto xeus_test_second = std::async(std::launch::async, xeus_test_half, 500, 1000);
long xeus_test_async_sum = xeus_test_first.get() + xeus_test_second.get();
if (xeus_test_async_sum != 500500) std::cerr << "async sum is " << xeus_test_async_sum << std::endl;

// XEUS-TESTER NEW CELL
// a mutex around a plain counter, and a thread_local that every thread has for itself
std::mutex xeus_test_mutex;
long xeus_test_locked = 0;
thread_local int xeus_test_local = 5;
std::atomic<int> xeus_test_local_wrong{0};
auto xeus_test_lock_work = [] {
    if (xeus_test_local != 5) ++xeus_test_local_wrong;
    for (int i = 0; i < 10000; ++i)
    {
        std::lock_guard<std::mutex> lock(xeus_test_mutex);
        ++xeus_test_locked;
        ++xeus_test_local;
    }
    if (xeus_test_local != 10005) ++xeus_test_local_wrong;
};
{
    std::vector<std::thread> threads;
    for (int i = 0; i < 4; ++i) threads.emplace_back(xeus_test_lock_work);
    for (auto& t : threads) t.join();
}
if (xeus_test_locked != 40000) std::cerr << "locked counter is " << xeus_test_locked << std::endl;
if (xeus_test_local_wrong != 0 || xeus_test_local != 5) std::cerr << "thread_local is shared between threads" << std::endl;

// XEUS-TESTER NEW CELL
// a thread started by a top-level statement of the cell that defines its function
int xeus_test_same_cell_value = 0;
void xeus_test_same_cell() { xeus_test_same_cell_value = 42; }
std::thread xeus_test_same_cell_thread(xeus_test_same_cell);
xeus_test_same_cell_thread.join();
if (xeus_test_same_cell_value != 42) std::cerr << "thread of the same cell: " << xeus_test_same_cell_value << std::endl;

// XEUS-TESTER NEW CELL
// more threads at once than the kernel has workers (4): an error, not a deadlock
std::atomic<bool> xeus_test_go{false};
bool xeus_test_refused = false;
{
    std::vector<std::thread> threads;
    try
    {
        for (int i = 0; i < 5; ++i) threads.emplace_back([] { while (!xeus_test_go) std::this_thread::yield(); });
    }
    catch (const std::system_error&)
    {
        xeus_test_refused = true;
    }
    xeus_test_go = true;
    for (auto& t : threads) t.join();
    if (!xeus_test_refused || threads.size() != 4) std::cerr << "started " << threads.size() << " threads at once" << std::endl;
}

// XEUS-TESTER NEW CELL
// what a thread writes is shown (not checked: the line is in the test's output)
std::thread xeus_test_writer([] { std::cout << "xeus-cpp threads: written by a thread" << std::endl; });
xeus_test_writer.join();

// XEUS-TESTER NEW CELL
// half the workers are reported as cores, so that a program which starts that
// many threads twice still gets them; a thread can sleep
if (std::thread::hardware_concurrency() != 2) std::cerr << "hardware_concurrency is " << std::thread::hardware_concurrency() << std::endl;
std::thread xeus_test_sleeper([] { std::this_thread::sleep_for(std::chrono::milliseconds(10)); });
xeus_test_sleeper.join();

// XEUS-TESTER NEW CELL
// the workers are back: threads again, on wasm64 too
std::thread xeus_test_again(xeus_test_count, 1);
xeus_test_again.join();
std::cout << "xeus-cpp threads: counter " << xeus_test_counter << ", async sum " << xeus_test_async_sum
          << ", locked " << xeus_test_locked << ", same cell " << xeus_test_same_cell_value
          << ", pointer size " << sizeof(void*) << std::endl;
