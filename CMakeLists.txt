cmake_minimum_required(VERSION 3.20 FATAL_ERROR)
project(CepGenFpmc CXX Fortran)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CEPGEN_PATH ${CEPGEN_PATH} $ENV{CEPGEN_PATH})
set(CMAKE_MODULE_PATH ${CMAKE_SOURCE_DIR}/cmake ${CEPGEN_PATH}/share/cmake ${CEPGEN_PATH}/cmake)

find_package(CepGen REQUIRED)

#----- build FPMC from its sources (FPMC_PATH variable, or environment)

if(NOT FPMC_PATH)
  set(FPMC_PATH $ENV{FPMC_PATH})
endif()
if(NOT EXISTS "${FPMC_PATH}/Fpmc/Fpmc.h")
  message(FATAL_ERROR "FPMC sources not found in '${FPMC_PATH}'. Please set FPMC_PATH to a clone of https://github.com/fpmc-hep/fpmc")
endif()
get_filename_component(FPMC_PATH "${FPMC_PATH}" ABSOLUTE)
if(NOT CMAKE_GENERATOR MATCHES "Makefiles")
  message(FATAL_ERROR "The FPMC Fortran sources can only be built using Makefiles. Please use e.g. -G\"Unix Makefiles\"")
endif()
list(APPEND CMAKE_PREFIX_PATH $ENV{CLHEP_DIR} $ENV{HEPMC_DIR})  # hints for the FPMC dependencies
add_subdirectory(${FPMC_PATH} fpmc EXCLUDE_FROM_ALL)
foreach(_mod sqme_aaaa sqme_aaww sqme_aazz)  # inline functions used by other files are lost if optimised
  target_compile_options(${_mod} PRIVATE -O0)
endforeach()

#----- build the process library

# FPMC (and its version of HERWIG) is embedded in this library, instead of being linked to it, as its symbols
# must not be mixed up with the ones of any other HERWIG-dependent CepGen add-on loaded at runtime.

file(GLOB SOURCES src/*.cpp)
set(FPMC_OBJECTS)
foreach(_mod FPMCCore HerwigCore CHIDe KMR_lumi KMR_lumi_2 excl_aaaa softc miscellaneous sqme_aaaa sqme_aaww sqme_aazz)
  list(APPEND FPMC_OBJECTS $<TARGET_OBJECTS:${_mod}>)
endforeach()
add_library(CepGenFpmc SHARED ${SOURCES} ${FPMC_PATH}/Fpmc/External/comphep_interface/comphep_wraper.cpp ${FPMC_OBJECTS})
target_compile_features(CepGenFpmc PRIVATE cxx_std_17)
set_target_properties(CepGenFpmc PROPERTIES LINKER_LANGUAGE CXX)
target_include_directories(CepGenFpmc PRIVATE ${CMAKE_SOURCE_DIR} ${FPMC_PATH} ${FPMC_PATH}/Fpmc ${FPMC_PATH}/Herwig
  ${CLHEP_INCLUDE})
target_link_libraries(CepGenFpmc PRIVATE CepGen::CepGen ${CLHEP_LIB} ${HEPMC_LIB} ${HEPMC_FIO_LIB} ${GSL_LIB}
  ${GSL_CBLAS_LIB} ${CMAKE_Fortran_IMPLICIT_LINK_LIBRARIES})
target_link_directories(CepGenFpmc PRIVATE ${CMAKE_Fortran_IMPLICIT_LINK_DIRECTORIES})
if(LHAPDF_LIB)
  target_link_libraries(CepGenFpmc PRIVATE ${LHAPDF_LIB})
else()
  message(STATUS "LHAPDF not found. FPMC processes relying on its parton densities will not be usable.")
endif()
if(UNIX AND NOT APPLE)
  # - our random number generator, listed first, overrides the HERWIG one
  # - all Fortran/C symbols are kept local
  target_link_options(CepGenFpmc PRIVATE -Wl,--allow-multiple-definition
    -Wl,--version-script=${CMAKE_SOURCE_DIR}/cmake/fpmc_symbols.map)
  if(LHAPDF_LIB)
    target_link_options(CepGenFpmc PRIVATE -Wl,-z,defs)  # spot any missing symbol at the linking stage
  endif()
  set_target_properties(CepGenFpmc PROPERTIES LINK_DEPENDS ${CMAKE_SOURCE_DIR}/cmake/fpmc_symbols.map)
endif()

include(GNUInstallDirs)
install(TARGETS CepGenFpmc DESTINATION ${CMAKE_INSTALL_LIBDIR})

file(GLOB_RECURSE input_cards RELATIVE ${PROJECT_SOURCE_DIR} cards/*)
foreach(_files ${input_cards})
  configure_file(${_files} ${_files} COPYONLY)
endforeach()

# tables required by some FPMC processes, searched for relatively to the working directory
file(COPY ${FPMC_PATH}/Fpmc/External/CHIDe/Data/ DESTINATION ${PROJECT_BINARY_DIR}/External/CHIDe/Data)
file(COPY ${FPMC_PATH}/Fpmc/External/kmrlumi2/mrst2002nlo.dat DESTINATION ${PROJECT_BINARY_DIR}/External/kmrlumi2)
file(COPY ${FPMC_PATH}/Fpmc/External/excl_aaaa/MG_standalone_eft_ttbar/Cards
  DESTINATION ${PROJECT_BINARY_DIR}/External/excl_aaaa/MG_standalone_eft_ttbar)
