# CPP11 · CMake: Building Real Projects

Episode 11 of *C++ Programming Course - Beginner to Advanced*. The same source, the same compiler, the same `CMakeLists.txt`, and one build is many times faster than the other: the difference is one word, the build type. What CMake does and what Ninja does; the smallest `CMakeLists.txt`; configure, build, run; a build folder you can throw away; library targets, `PUBLIC` and `PRIVATE`; why only the changed parts are built again; presets; `find_package` and `FetchContent`; and the older style you'll meet in other projects.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Build the project

The finished project is [`code/toolbox/`](code/toolbox/): a library and three programs, with the presets `debug` and `release`. From inside it:

```
cmake --preset release
cmake --build build/release
./build/release/two_sum
```

Its [`CMakeLists.txt`](code/toolbox/CMakeLists.txt):

```cmake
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
```

And [`CMakePresets.json`](code/toolbox/CMakePresets.json), which remembers the word for you:

```json
{
  "version": 6,
  "configurePresets": [
    {
      "name": "debug",
      "generator": "Ninja",
      "binaryDir": "build/debug",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Debug" }
    },
    {
      "name": "release",
      "generator": "Ninja",
      "binaryDir": "build/release",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Release" }
    }
  ]
}
```

## Problem time

### 1 · Eleven programs, one file

[`code/problems/`](code/problems/) has eleven programs from episodes 4 to 7, one source file each. Write one `CMakeLists.txt` that builds them all. A hint: CMake has a loop, `foreach`.

<details>
<summary>One solution</summary>

`foreach` walks through a list of names, like a range-`for`. For each name, it adds a program made from the file with the same name. [`code/problems/CMakeLists.txt`](code/problems/CMakeLists.txt):

```cmake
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
```

```
cmake -B build -G Ninja
cmake --build build
```

That's 22 steps: each program is compiled and linked. Some of them, run:

```
$ ./build/two_sum
35 + 65
no pair
$ ./build/gcd
12 after 2 steps
1 after 44 steps
$ echo 97 | ./build/prime
97 is prime
$ echo 4 | ./build/pyramid
   *
  ***
 *****
*******
```

Ninja runs steps side by side, on different processor cores, so it was several times faster than eleven `g++` commands one after another. The times of five runs of each are in [`code/output_problems_runs.txt`](code/output_problems_runs.txt).
</details>

### 2 · How many steps?

The toolbox is built. Now change one file, and build again. How many steps does Ninja run if you change

1. `README.md`
2. `primes.cpp`, the program that lists the primes
3. `mathx.hpp`, the library's header

Follow the arrows in the `CMakeLists.txt` above before you look.

<details>
<summary>The answers</summary>

**1. None.** The README isn't in the plan:

```
$ cmake --build build
ninja: no work to do.
```

**2. Two.** Compile it, and link it:

```
$ cmake --build build
[1/2] Building CXX object CMakeFiles/primes.dir/primes.cpp.o
[2/2] Linking CXX executable primes
```

**3. Seven.** Four source files include the header, so all four are compiled again; then the library is packed, and two programs are linked:

```
$ cmake --build build
[1/7] Building CXX object CMakeFiles/mathx.dir/mathx/gcd.cpp.o
[2/7] Building CXX object CMakeFiles/mathx.dir/mathx/prime.cpp.o
[3/7] Linking CXX static library libmathx.a
[4/7] Building CXX object CMakeFiles/fraction.dir/fraction.cpp.o
[5/7] Building CXX object CMakeFiles/primes.dir/primes.cpp.o
[6/7] Linking CXX executable fraction
[7/7] Linking CXX executable primes
```

Changing a popular header costs the most.
</details>

## Interview corner

**This program saves two scores. The Debug build says 2, and the Release build says 0, without an error or a warning. What's the difference between Debug and Release, and what went wrong here?** Try answering out loud in thirty seconds.

[`code/interview/saved.cpp`](code/interview/saved.cpp):

```cpp
#include <cassert>
#include <print>
#include <vector>

bool save(std::vector<int>& scores, int score) {
    scores.push_back(score);
    return true;
}

int main() {
    std::vector<int> scores;
    assert(save(scores, 72));
    assert(save(scores, 85));
    std::println("{} scores saved", scores.size());
}
```

```
$ ./debug/saved
2 scores saved
$ ./release/saved
0 scores saved
```

<details>
<summary>A strong answer</summary>

Release adds one more option: it defines a name, `NDEBUG`, and that switches off every `assert`. Not only the check: everything between the brackets is gone. Here, that was the saving. This is what's left after the preprocessor ([`code/output_interview_text.txt`](code/output_interview_text.txt)): `(static_cast<void> (0))`.

So do the work first, and then assert that it worked ([`code/interview/saved_fixed.cpp`](code/interview/saved_fixed.cpp)):

```
$ ./release/saved
2 scores saved
```

Debug has no optimization, information for the debugger, and asserts on: it's for finding bugs. Release has optimization on, and asserts off: it's for speed. They can behave differently, so test the build that you're going to ship.
</details>

## Next

CPP12 · Debugging: Reading Errors & Using a Debugger: a crash that says only "Segmentation fault", and the two commands that find the line.
