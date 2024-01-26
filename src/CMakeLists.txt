file(GLOB PYXYZ_HEADER_LIST CONFIGURE_DEPENDS "${PyxyzBase_SOURCE_DIR}/include/pyxyz/*.h")

pybind11_add_module(pyxyz_base
    main.cpp
    confpool.cpp
    molproxy.cpp
    utils.cpp
    ${PYXYZ_HEADER_LIST}
)

target_include_directories(pyxyz_base PUBLIC ../include)
target_compile_features(pyxyz_base PUBLIC cxx_std_17)
set_target_properties(pyxyz_base PROPERTIES CXX_EXTENSIONS OFF)
set_target_properties(pyxyz_base PROPERTIES POSITION_INDEPENDENT_CODE ON)
set_target_properties(pyxyz_base PROPERTIES LINKER_LANGUAGE CXX)

# External library dependencies
target_link_libraries(pyxyz_base PRIVATE fmt::fmt GSL::gslcblas Eigen3::Eigen nlohmann_json::nlohmann_json)

# Dependencies on my libraries (see /deps/...) 
target_link_libraries(pyxyz_base PRIVATE ChemCppUtils::ChemCppUtils)

target_compile_definitions(pyxyz_base PRIVATE
    BOOST_UBLAS_NDEBUG
    NDEBUG
)
if (WIN32)
    target_compile_definitions(pyxyz_base PRIVATE
        BOOST_ALL_NO_LIB
        BOOST_ALL_DYN_LINK
        PYXYZ_WINDOWS_BUILD
    )
endif()

if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    set(PYXYZ_CFLAGS -Wno-deprecated -pedantic -O3)
else()
    message(FATAL_ERROR "Unsupported C++ compiler. Only GNU C++ compiler is allowed.")
endif()

target_compile_options(pyxyz_base PRIVATE ${PYXYZ_CFLAGS})
target_link_options(pyxyz_base PRIVATE ${PYXYZ_CFLAGS})

# IDEs should put the headers in a nice place
source_group(
  TREE "${PROJECT_SOURCE_DIR}/include"
  PREFIX "Header Files"
  FILES ${HEADER_LIST})
