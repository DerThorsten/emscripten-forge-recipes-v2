# 3.29: policy CMP0156, every static library once on the link line. The
# opencv libraries need each other in a circle, cmake then repeats them, and
# wasm-ld takes the same object from both ("duplicate symbol: cv::imread").
cmake_minimum_required(VERSION 3.29)
project(test_opencv CXX)

find_package(OpenCV REQUIRED COMPONENTS
    core
    dnn
    gapi
    imgproc
    imgcodecs
    shape
    video
    videoio
    objdetect
    stitching
)

add_executable(test_opencv test_opencv.cpp)
target_compile_options(test_opencv PRIVATE
    -sSUPPORT_LONGJMP=wasm
    -fwasm-exceptions
)
target_link_libraries(test_opencv PRIVATE
    opencv_dnn
    opencv_gapi
    opencv_imgcodecs
    opencv_shape
    opencv_video
    opencv_videoio
    opencv_objdetect
    opencv_stitching
)
target_link_options(test_opencv PRIVATE
    -sSUPPORT_LONGJMP=wasm
    -fwasm-exceptions
    -sMAIN_MODULE=1
    -sINITIAL_MEMORY=67108864
    -sALLOW_MEMORY_GROWTH=1
    -sEXIT_RUNTIME=1
    -sNO_INVOKE_RUN=0
    -sNODEJS_CATCH_EXIT=0
    -sNODEJS_CATCH_REJECTION=0
)

set_target_properties(test_opencv PROPERTIES
    SUFFIX ".js"
)
