cmake_minimum_required(VERSION 3.25)
project(bars LANGUAGES CXX)
add_library(bars bars.cpp)
target_include_directories(bars PUBLIC .)
