cmake_minimum_required(VERSION 3.25)
project(weather LANGUAGES CXX)

add_library(temperature temperature.cpp)
target_include_directories(temperature PUBLIC .)
target_compile_features(temperature PUBLIC cxx_std_23)
target_compile_options(temperature PRIVATE -Wall -Wextra)

add_executable(weather main.cpp)
target_link_libraries(weather PRIVATE temperature)
