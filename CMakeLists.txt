cmake_minimum_required(VERSION 3.4...3.18)

project(
  PyxyzBase
  VERSION 0.1
  DESCRIPTION "C++ backend of PyXYZ - A Python Library for Molecular Geometry Manipulation"
  LANGUAGES CXX)

if(CMAKE_PROJECT_NAME STREQUAL PROJECT_NAME)
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
    set(Boost_USE_STATIC_LIBS OFF CACHE BOOL "use static libraries from Boost")
endif()

find_package(pybind11 REQUIRED)
find_package(fmt REQUIRED)
find_package(Eigen3 REQUIRED NO_MODULE)
find_package(Boost COMPONENTS system filesystem REQUIRED)
find_package(GSL REQUIRED)

# The compiled library code is here
add_subdirectory(modules)

# The compiled library code is here
add_subdirectory(src)

if((CMAKE_PROJECT_NAME STREQUAL PROJECT_NAME OR MODERN_CMAKE_BUILD_TESTING)
   AND BUILD_TESTING)
  add_subdirectory(tests)
endif()
