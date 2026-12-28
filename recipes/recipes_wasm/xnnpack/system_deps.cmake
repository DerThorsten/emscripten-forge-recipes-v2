# Use cpuinfo and FXdiv from our packages: XNNPACK and pthreadpool only add
# their own copy when no such target exists. (CMAKE_PROJECT_INCLUDE runs for
# every project() call.)
if(NOT TARGET cpuinfo)
    add_library(cpuinfo STATIC IMPORTED GLOBAL)
    set_target_properties(cpuinfo PROPERTIES
        IMPORTED_LOCATION "${CMAKE_PREFIX_PATH}/lib/libcpuinfo.a"
        INTERFACE_INCLUDE_DIRECTORIES "${CMAKE_PREFIX_PATH}/include")
endif()
if(NOT TARGET fxdiv)
    add_library(fxdiv INTERFACE IMPORTED GLOBAL)
    set_target_properties(fxdiv PROPERTIES
        INTERFACE_INCLUDE_DIRECTORIES "${CMAKE_PREFIX_PATH}/include")
endif()
