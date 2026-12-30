# Find the FPMC (https://github.com/fpmc-hep/fpmc) sources and libraries.
# FPMC_PATH (variable, or environment) is the path to its sources, FPMC_BUILD_PATH the one to its build directory
# (by default, ${FPMC_PATH}/build).
set(FPMC_PATHS ${FPMC_PATH} $ENV{FPMC_PATH})
set(FPMC_BUILD_PATHS ${FPMC_BUILD_PATH} $ENV{FPMC_BUILD_PATH})
foreach(_path ${FPMC_PATHS})
  list(APPEND FPMC_BUILD_PATHS ${_path}/build ${_path})
endforeach()

find_path(Fpmc_INCLUDE_DIR NAMES Fpmc/Fpmc.h HINTS ${FPMC_PATHS} PATH_SUFFIXES include)
find_path(Fpmc_HERWIG_INCLUDE_DIR NAMES herwig.h HINTS ${FPMC_PATHS} PATH_SUFFIXES Herwig include)
find_library(Fpmc_LIBRARY NAMES Fpmc HINTS ${FPMC_BUILD_PATHS} PATH_SUFFIXES lib lib64)
find_library(Fpmc_COMPHEP_LIBRARY NAMES comphep HINTS ${FPMC_BUILD_PATHS}
    PATH_SUFFIXES Fpmc/External/comphep_interface lib lib64)
find_library(CLHEP_LIBRARY NAMES CLHEP)
find_path(CLHEP_INCLUDE_DIR NAMES CLHEP/Random/JamesRandom.h)
find_library(LHAPDF_LIBRARY NAMES LHAPDF)  # only required for processes probing the partons content

include(FindPackageHandleStandardArgs)
find_package_handle_standard_args(Fpmc
    REQUIRED_VARS Fpmc_LIBRARY Fpmc_COMPHEP_LIBRARY Fpmc_INCLUDE_DIR Fpmc_HERWIG_INCLUDE_DIR
                  CLHEP_LIBRARY CLHEP_INCLUDE_DIR)

if(Fpmc_FOUND AND NOT TARGET Fpmc::Fpmc)
  add_library(Fpmc::Fpmc UNKNOWN IMPORTED)
  set(_fpmc_dependencies ${Fpmc_COMPHEP_LIBRARY} ${CLHEP_LIBRARY})
  if(LHAPDF_LIBRARY)
    list(APPEND _fpmc_dependencies ${LHAPDF_LIBRARY})
  else()
    message(STATUS "LHAPDF not found. Processes relying on its parton densities will not be usable.")
  endif()
  set_target_properties(Fpmc::Fpmc PROPERTIES
    IMPORTED_LOCATION "${Fpmc_LIBRARY}"
    INTERFACE_INCLUDE_DIRECTORIES
      "${Fpmc_INCLUDE_DIR};${Fpmc_INCLUDE_DIR}/Fpmc;${Fpmc_HERWIG_INCLUDE_DIR};${CLHEP_INCLUDE_DIR}"
    INTERFACE_LINK_LIBRARIES "${_fpmc_dependencies}")
endif()

mark_as_advanced(Fpmc_INCLUDE_DIR Fpmc_HERWIG_INCLUDE_DIR Fpmc_LIBRARY Fpmc_COMPHEP_LIBRARY)
