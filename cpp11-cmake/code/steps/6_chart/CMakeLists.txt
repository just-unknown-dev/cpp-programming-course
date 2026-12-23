cmake_minimum_required(VERSION 3.25)
project(toolbox LANGUAGES CXX)

add_executable(two_sum two_sum.cpp)
target_compile_features(two_sum PRIVATE cxx_std_23)

add_library(mathx mathx/gcd.cpp mathx/prime.cpp)
target_include_directories(mathx PUBLIC mathx)
target_compile_features(mathx PUBLIC cxx_std_23)
target_compile_options(mathx PRIVATE -Wall -Wextra)

add_executable(primes primes.cpp)
target_link_libraries(primes PRIVATE mathx)

add_executable(fraction fraction.cpp)
target_link_libraries(fraction PRIVATE mathx)

include(FetchContent)
FetchContent_Declare(bars
    GIT_REPOSITORY /srv/git/bars.git
    GIT_TAG v1.0)
FetchContent_MakeAvailable(bars)

add_executable(chart chart.cpp)
target_link_libraries(chart PRIVATE mathx bars)
