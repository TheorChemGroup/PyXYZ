cmake_minimum_required(VERSION 3.12)
project(ChemCppUtils VERSION 1.0.0 LANGUAGES CXX)

# Create the library target
add_library(ChemCppUtils INTERFACE)

# Set the include directories for the library
target_include_directories(ChemCppUtils
    INTERFACE
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)

if((CMAKE_BUILD_TYPE STREQUAL "RelWithDebInfo"))
    target_compile_definitions(pyxyz_base PRIVATE
        CHEMCPPUTILS_ASSERTIONS_FILELINE
    )
endif()

# Specify the C++ standard
target_compile_features(ChemCppUtils INTERFACE cxx_std_17)
add_library(ChemCppUtils::ChemCppUtils ALIAS ChemCppUtils)
