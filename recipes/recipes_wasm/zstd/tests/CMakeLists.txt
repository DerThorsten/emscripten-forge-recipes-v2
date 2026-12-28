cmake_minimum_required(VERSION 3.15)
project(zstd_tests CXX)

set(CMAKE_CXX_STANDARD 17)

# Find zstd
find_package(zstd REQUIRED CONFIG)
# A second lookup must not redefine the imported targets
find_package(zstd REQUIRED CONFIG)

# Test executable that uses zstd
add_executable(test_zstd test_zstd.cpp)
target_link_libraries(test_zstd PRIVATE zstd::libzstd_static)

# Threaded flavor: also test compression with worker threads. main runs in a
# pthread so that it may block while the workers start.
if("$ENV{EM_FORGE_THREADS}" STREQUAL "1")
  target_compile_definitions(test_zstd PRIVATE TEST_THREADS)
  target_link_options(test_zstd PRIVATE -sPROXY_TO_PTHREAD -sEXIT_RUNTIME=1 -sINITIAL_MEMORY=256MB)
endif()
