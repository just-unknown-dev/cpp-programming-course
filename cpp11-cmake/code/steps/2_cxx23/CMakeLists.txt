cmake_minimum_required(VERSION 3.25)
project(toolbox LANGUAGES CXX)
add_executable(two_sum two_sum.cpp)
target_compile_features(two_sum PRIVATE cxx_std_23)
