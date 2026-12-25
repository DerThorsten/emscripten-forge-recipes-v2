cmake_minimum_required(VERSION 3.20)
project(ort_test CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(onnxruntime-wasm REQUIRED)

# The stack size and the other options every consumer needs come from the
# package (onnxruntime-wasmConfig.cmake); only what is special to the tests
# is set here.

# The threads flavor: the main thread cannot wait for new workers to start,
# so the threads of onnxruntime's pool (4, see test_ort.cpp) come from here.
set(THREAD_OPTIONS "")
if("$ENV{EM_FORGE_THREADS}" STREQUAL "1")
    set(THREAD_OPTIONS -sPTHREAD_POOL_SIZE=4)
endif()

# node: the CPU provider (node has no WebGPU)
add_executable(test_ort test_ort.cpp)
target_link_libraries(test_ort PRIVATE onnxruntime::onnxruntime_webassembly)
target_link_options(test_ort PRIVATE
    -sENVIRONMENT=node
    -sNODERAWFS=1   # Allow direct host-filesystem access from Node.js
    --profiling-funcs  # function names in a stack trace
    ${THREAD_OPTIONS}
)

# browser (browser_test.py): the CPU and the WebGPU provider.
# JSPI: the WebGPU provider waits for the browser (adapter, device, reading
# buffers back).
add_executable(test_ort_web test_ort.cpp)
target_compile_definitions(test_ort_web PRIVATE ORT_TEST_WEBGPU)
target_link_libraries(test_ort_web PRIVATE onnxruntime::onnxruntime_webassembly)
target_link_options(test_ort_web PRIVATE
    -sENVIRONMENT=web,worker
    -sJSPI=1
    -sMODULARIZE=1
    -sEXPORT_NAME=createOrtTest
    --preload-file ${CMAKE_CURRENT_SOURCE_DIR}/model.onnx@/tests/model.onnx
    --profiling-funcs
    ${THREAD_OPTIONS}
)
