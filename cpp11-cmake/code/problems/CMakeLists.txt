cmake_minimum_required(VERSION 3.25)
project(problems LANGUAGES CXX)

foreach(name
        fizzbuzz leap              # episode 4
        digits prime               # episode 5
        triangle pyramid
        gcd power                  # episode 6
        reverse palindrome two_sum # episode 7
)
    add_executable(${name} ${name}.cpp)
    target_compile_features(${name} PRIVATE cxx_std_23)
    target_compile_options(${name} PRIVATE -Wall -Wextra)
endforeach()
