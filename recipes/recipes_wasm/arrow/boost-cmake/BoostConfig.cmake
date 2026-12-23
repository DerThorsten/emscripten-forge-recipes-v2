# Stand-in for the build: arrow calls find_package(Boost), which is config mode
# only since cmake 4 (no FindBoost module), and libboost-headers ships the
# headers only, no cmake files.
set(Boost_INCLUDE_DIRS "$ENV{PREFIX}/include")
set(Boost_LIBRARIES "")
if(NOT TARGET Boost::headers)
  add_library(Boost::headers INTERFACE IMPORTED)
  target_include_directories(Boost::headers INTERFACE "${Boost_INCLUDE_DIRS}")
  add_library(Boost::boost INTERFACE IMPORTED)
  target_link_libraries(Boost::boost INTERFACE Boost::headers)
  add_library(Boost::disable_autolinking INTERFACE IMPORTED)
  add_library(Boost::dynamic_linking INTERFACE IMPORTED)
endif()
