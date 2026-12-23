cmake_minimum_required(VERSION 3.25)
project(party LANGUAGES CXX)

add_executable(party_test on_list.cpp on_list_test.cpp)
target_compile_features(party_test PRIVATE cxx_std_23)

enable_testing()
find_package(GTest REQUIRED)
target_link_libraries(party_test PRIVATE GTest::gtest_main)

include(GoogleTest)
gtest_discover_tests(party_test)
