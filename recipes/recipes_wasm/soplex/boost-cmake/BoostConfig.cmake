# Stand-in for the build: soplex calls find_package(Boost) in config mode, and
# libboost-headers ships the headers only, no cmake files. Without Boost,
# soplex is built without its rational solver.
set(Boost_INCLUDE_DIRS "$ENV{PREFIX}/include")
set(Boost_LIBRARIES "")
# (soplex uses MPFR with Boost >= 107000 only)
file(STRINGS "${Boost_INCLUDE_DIRS}/boost/version.hpp" _boost_version REGEX "#define BOOST_VERSION ")
string(REGEX REPLACE ".* ([0-9]+).*" "\\1" Boost_VERSION_MACRO "${_boost_version}")
if(NOT TARGET Boost::headers)
  add_library(Boost::headers INTERFACE IMPORTED)
  target_include_directories(Boost::headers INTERFACE "${Boost_INCLUDE_DIRS}")
  add_library(Boost::boost INTERFACE IMPORTED)
  target_link_libraries(Boost::boost INTERFACE Boost::headers)
endif()
