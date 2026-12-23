cmake_minimum_required(VERSION 3.25)
project(toolbox LANGUAGES CXX)

add_executable(two_sum two_sum.cpp)
target_compile_features(two_sum PRIVATE cxx_std_23)

add_library(mathx mathx/gcd.cpp mathx/prime.cpp)
target_include_directories(mathx PRIVATE mathx)

add_executable(primes primes.cpp)
target_link_libraries(primes PRIVATE mathx)
