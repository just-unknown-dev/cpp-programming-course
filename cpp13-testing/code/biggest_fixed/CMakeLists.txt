cmake_minimum_required(VERSION 3.25)
project(biggest LANGUAGES CXX)

add_library(biggest biggest.cpp)
target_compile_features(biggest PUBLIC cxx_std_23)

enable_testing()
find_package(GTest REQUIRED)
include(GoogleTest)

add_executable(tests biggest_test.cpp)
target_link_libraries(tests PRIVATE biggest GTest::gtest_main)
gtest_discover_tests(tests)
