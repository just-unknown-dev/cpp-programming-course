cmake_minimum_required(VERSION 3.10)
project(toolbox)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_FLAGS "-O2 -Wall")
include_directories(mathx)

add_library(mathx mathx/gcd.cpp mathx/prime.cpp)
add_executable(primes primes.cpp)
target_link_libraries(primes mathx)
