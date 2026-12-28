cmake_minimum_required(VERSION 3.16)
project(test_xnnpack CXX)
set(CMAKE_CXX_STANDARD 17)

find_package(XNNPACK CONFIG REQUIRED)

add_executable(test_xnnpack test_xnnpack.cpp)
target_link_libraries(test_xnnpack PRIVATE XNNPACK::xnnpack)
# the test counts and limits the threads that are started
target_link_options(test_xnnpack PRIVATE -sALLOW_MEMORY_GROWTH -Wl,--wrap=pthread_create)
