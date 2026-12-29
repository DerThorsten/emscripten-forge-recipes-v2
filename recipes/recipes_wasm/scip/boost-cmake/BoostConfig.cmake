# Stand-in for the build: scip and soplex's cmake files call
# find_package(Boost) in config mode, and libboost-headers ships the headers
# only, no cmake files.
set(Boost_INCLUDE_DIRS "$ENV{PREFIX}/include")
set(Boost_LIBRARIES "")
if(NOT TARGET Boost::headers)
  add_library(Boost::headers INTERFACE IMPORTED)
  target_include_directories(Boost::headers INTERFACE "${Boost_INCLUDE_DIRS}")
  add_library(Boost::boost INTERFACE IMPORTED)
  target_link_libraries(Boost::boost INTERFACE Boost::headers)
endif()
