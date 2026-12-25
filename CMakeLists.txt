# SPDX-License-Identifier: AGPL-3.0-only
# test_ClockSamsungReversed: checks of ClockSamsungReversed.
# The original project had NO automated tests (a static reverse-engineering study plus an Android
# reconstruction). This repository adds:
#   csr_layout_smoke   smoke test (python): the reconstruction sources are complete, all XML parses,
#                      the icon script compiles, the evidence in doc_ is present.
#   csr_gradle_assemble builds the reconstruction ("UTC Clock", ./gradlew assembleDebug, both flavours) in a
#                      private copy. Skipped when no Android SDK is available.
# The program lives in SIBLING repositories (src_ClockSamsungReversed, doc_ClockSamsungReversed).
# Nothing is nested; override the paths with the cache variables below.
#
#   cmake -S test_ClockSamsungReversed -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(clock_samsung_reversed_tests NONE)

set(CSR_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src_ClockSamsungReversed" CACHE PATH
    "Path of the reconstruction repository (src_ClockSamsungReversed)")
set(CSR_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc_ClockSamsungReversed" CACHE PATH
    "Path of the documentation/evidence repository (doc_ClockSamsungReversed)")
set(CSR_ANDROID_SDK "$ENV{ANDROID_HOME}" CACHE PATH "Android SDK directory (default: $ANDROID_HOME, else ~/Android/Sdk)")
option(CSR_GRADLE_OFFLINE "Run gradle with --offline (use the local gradle cache only)" OFF)

get_filename_component(CSR_SRC_DIR "${CSR_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(CSR_DOC_DIR "${CSR_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${CSR_SRC_DIR}/reconstruction/settings.gradle")
  message(FATAL_ERROR
    "test_ClockSamsungReversed: the sources (src_ClockSamsungReversed) were not found at '${CSR_SRC_DIR}'.\n"
    "Clone/place src_ClockSamsungReversed next to test_ClockSamsungReversed, or pass -DCSR_SRC_DIR=/path/to/src_ClockSamsungReversed.")
endif()
if(NOT EXISTS "${CSR_DOC_DIR}/analysis")
  message(STATUS "test_ClockSamsungReversed: doc_ClockSamsungReversed not found at '${CSR_DOC_DIR}' (the evidence check is skipped).")
endif()
if(NOT CSR_ANDROID_SDK)
  set(CSR_ANDROID_SDK "$ENV{HOME}/Android/Sdk")
endif()

enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)

add_test(NAME csr_layout_smoke
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/check_layout.py ${CSR_SRC_DIR} ${CSR_DOC_DIR})

if(CSR_GRADLE_OFFLINE)
  set(_csr_off ON)
else()
  set(_csr_off OFF)
endif()
add_test(NAME csr_gradle_assemble
         COMMAND sh ${CMAKE_CURRENT_SOURCE_DIR}/tests/gradle_assemble.sh
                 ${CSR_SRC_DIR} ${CMAKE_BINARY_DIR}/gradle_work ${CSR_ANDROID_SDK} ${_csr_off})
set_tests_properties(csr_gradle_assemble PROPERTIES SKIP_RETURN_CODE 77 TIMEOUT 1800)
