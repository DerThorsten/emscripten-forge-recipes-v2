# Stand-in for the test: CGAL's cmake files call find_package(Boost) in config
# mode (cmake >= 3.30 has no FindBoost module), and libboost-headers ships the
# headers only, no cmake files.
set(Boost_INCLUDE_DIRS "$ENV{PREFIX}/include")
set(Boost_LIBRARIES "")
if(NOT TARGET Boost::boost)
  add_library(Boost::boost INTERFACE IMPORTED)
  target_include_directories(Boost::boost INTERFACE "${Boost_INCLUDE_DIRS}")
endif()
