cmake_minimum_required(VERSION 3.20)
project(openexr_test C CXX)
set(CMAKE_CXX_STANDARD 17)
find_package(OpenEXR REQUIRED CONFIG)

add_executable(test_openexr test_openexr.cpp)
target_link_libraries(test_openexr PRIVATE OpenEXR::OpenEXR)
target_link_options(test_openexr PRIVATE
  -sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=1MB -sEXIT_RUNTIME=1 -Wl,--wrap=pthread_create)

# (main in a thread, so that it may block while the pool starts)
if("$ENV{EM_FORGE_THREADS}" STREQUAL "1")
  target_compile_definitions(test_openexr PRIVATE TEST_THREADS)
  target_link_options(test_openexr PRIVATE -sPROXY_TO_PTHREAD)
endif()
