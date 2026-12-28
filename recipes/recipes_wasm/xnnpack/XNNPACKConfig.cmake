get_filename_component(_XNNPACK_PREFIX "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)

if(NOT TARGET XNNPACK::xnnpack-microkernels-prod)
    add_library(XNNPACK::xnnpack-microkernels-prod STATIC IMPORTED)
    set_target_properties(XNNPACK::xnnpack-microkernels-prod PROPERTIES
        IMPORTED_LOCATION "${_XNNPACK_PREFIX}/lib/libxnnpack-microkernels-prod.a"
    )
endif()

if(NOT TARGET XNNPACK::xnnpack)
    add_library(XNNPACK::xnnpack STATIC IMPORTED)
    set_target_properties(XNNPACK::xnnpack PROPERTIES
        IMPORTED_LOCATION "${_XNNPACK_PREFIX}/lib/libXNNPACK.a"
        INTERFACE_INCLUDE_DIRECTORIES "${_XNNPACK_PREFIX}/include"
        INTERFACE_LINK_LIBRARIES "XNNPACK::xnnpack-microkernels-prod;${_XNNPACK_PREFIX}/lib/libpthreadpool.a;${_XNNPACK_PREFIX}/lib/libcpuinfo.a"
    )
endif()

unset(_XNNPACK_PREFIX)
