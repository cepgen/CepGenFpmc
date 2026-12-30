cmake_minimum_required(VERSION 3.20 FATAL_ERROR)
project(CepGenFpmc CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CEPGEN_PATH ${CEPGEN_PATH} $ENV{CEPGEN_PATH})
set(CMAKE_MODULE_PATH ${CMAKE_SOURCE_DIR}/cmake ${CEPGEN_PATH}/share/cmake ${CEPGEN_PATH}/cmake)

find_package(CepGen REQUIRED)
find_package(Fpmc REQUIRED)

file(GLOB SOURCES src/*.cpp)
add_library(CepGenFpmc SHARED ${SOURCES})
include_directories(${CMAKE_SOURCE_DIR})
target_link_libraries(CepGenFpmc PRIVATE CepGen::CepGen Fpmc::Fpmc)

include(GNUInstallDirs)
install(TARGETS CepGenFpmc DESTINATION ${CMAKE_INSTALL_LIBDIR})

file(GLOB_RECURSE input_cards RELATIVE ${PROJECT_SOURCE_DIR} cards/*)
foreach(_files ${input_cards})
  configure_file(${_files} ${_files} COPYONLY)
endforeach()
