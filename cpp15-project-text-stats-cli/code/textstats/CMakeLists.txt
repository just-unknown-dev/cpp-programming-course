cmake_minimum_required(VERSION 3.25)
project(textstats LANGUAGES CXX)

add_library(stats stats.cpp)
target_include_directories(stats PUBLIC .)
target_compile_features(stats PUBLIC cxx_std_23)
target_compile_options(stats PRIVATE -Wall -Wextra)

add_executable(textstats main.cpp)
target_link_libraries(textstats PRIVATE stats)

enable_testing()
find_package(GTest REQUIRED)
include(GoogleTest)

add_executable(tests tests/stats_test.cpp)
target_link_libraries(tests PRIVATE stats GTest::gtest_main)
gtest_discover_tests(tests)
