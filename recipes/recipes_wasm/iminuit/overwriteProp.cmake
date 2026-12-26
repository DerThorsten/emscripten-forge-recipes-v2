set_property(GLOBAL PROPERTY TARGET_SUPPORTS_SHARED_LIBS TRUE)
set(CMAKE_SHARED_LIBRARY_CREATE_C_FLAGS "-s WASM_BIGINT")
set(CMAKE_SHARED_LIBRARY_CREATE_CXX_FLAGS "-s WASM_BIGINT -fexceptions")
set(CMAKE_STRIP FALSE)  # used by default in pybind11 on .so modules

# FindPython (through pybind11) gets the cross python of the build
# environment. With CMP0190 (cmake >= 4.1; iminuit 2.34 asks for the policies
# up to 4.4) it would run that interpreter with CMAKE_CROSSCOMPILING_EMULATOR,
# which is node: "Cannot run the interpreter".
if(POLICY CMP0190)
  cmake_policy(SET CMP0190 OLD)
endif()
