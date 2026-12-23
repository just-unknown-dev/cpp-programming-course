# CPP09 · From Source to Executable: Compiling & Linking

Episode 9 of *C++ Programming Course - Beginner to Advanced*. The compiler has no complaints, and the build fails anyway: undefined reference. We stop `g++` after each of its four steps and look inside the file it leaves: the preprocessor, and why macros can surprise you; the compiler and its assembly; the assembler, and the hole it leaves in the machine code; and the linker that fills it. Then reading `undefined reference` and `multiple definition`; why overloads have different names inside; static and shared libraries; the loader's error; and why building in pieces is fast.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Which step stops it?

Four broken programs. Each one is stopped at a different step: the preprocessor, the compiler, the linker, or the loader when the program starts. Which is which?

1. An include with a typo: `#include <pritn>`.
2. An `int` that gets a text: `int n = "seven";`.
3. `main` calls `cube(3)`. The line `int cube(int x);` is there, but `cube` is defined nowhere.
4. Everything builds, with a shared library. Then somebody deletes the library.

Decide before you look.

<details>
<summary>The answers</summary>

**1. The preprocessor.** There's no such file to paste ([`code/errors/typo_include.cpp`](code/errors/typo_include.cpp)):

```
$ g++ -std=c++23 -Wall -o app typo_include.cpp
typo_include.cpp:1:10: fatal error: pritn: No such file or directory
    1 | #include <pritn>
      |          ^~~~~~~
compilation terminated.
```

**2. The compiler.** The types don't fit ([`code/errors/wrong_type.cpp`](code/errors/wrong_type.cpp)):

```
$ g++ -std=c++23 -Wall -o app wrong_type.cpp
wrong_type.cpp: In function 'int main()':
wrong_type.cpp:4:13: error: invalid conversion from 'const char*' to 'int' [-fpermissive]
    4 |     int n = "seven";
      |             ^~~~~~~
      |             |
      |             const char*
```

**3. The linker.** `main` has a call with a hole in it, and no file has a `cube` to fill it ([`code/errors/no_body.cpp`](code/errors/no_body.cpp)):

```
$ g++ -std=c++23 -Wall -o app no_body.cpp
/usr/bin/ld: /tmp/ccfPgLg7.o: in function `main':
no_body.cpp:(.text+0xe): undefined reference to `cube(int)'
collect2: error: ld returned 1 exit status
```

**4. The loader.** The whole build works, and the program doesn't start ([`code/main.cpp`](code/main.cpp), built with `libpowers.so`):

```
$ ./app
49
$ rm libpowers.so
$ ./app
./app: error while loading shared libraries: libpowers.so: cannot open shared object file: No such file or directory
```

The earlier, the better: that last one, your users would find.
</details>

### 2 · It's right there!

[`code/area_main.cpp`](code/area_main.cpp) promises that `area` takes an `int`:

```cpp
#include <print>

double area(int radius);

int main() {
    std::println("{:.2f}", area(2));
}
```

[`code/area.cpp`](code/area.cpp) defines an `area` that takes a `double`:

```cpp
double area(double radius) {
    return 3.14159 * radius * radius;
}
```

An `int` fits in a `double`, and each file compiles. But the linker says no:

```
$ g++ -std=c++23 -Wall -Wextra -c area_main.cpp area.cpp
$ g++ -o area area_main.o area.o
/usr/bin/ld: area_main.o: in function `main':
area_main.cpp:(.text+0xe): undefined reference to `area(int)'
collect2: error: ld returned 1 exit status
```

Why? The function is right there.

<details>
<summary>One solution</summary>

Ask `nm` which names are in the object files (`U`: needed here, `T`: defined here):

```
$ nm -C area_main.o | grep area
                 U area(int)
$ nm -C area.o
0000000000000000 T area(double)
```

`area(int)` and `area(double)` are two different names, so the one can't fill the hole for the other. Correct the promise ([`code/area_main_fixed.cpp`](code/area_main_fixed.cpp)), and it links:

```
$ g++ -std=c++23 -Wall -o area area_main_fixed.cpp area.cpp
$ ./area
12.57
```

When the linker can't find a function that you can see, compare the parameter types.
</details>

## Interview corner

**What happens when you compile a C++ program?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The preprocessor pastes in the includes and replaces the macros. The compiler checks the result and turns it into assembly. The assembler turns that into machine code, in an object file, with holes for everything defined somewhere else. The linker joins the object files and libraries, and fills the holes.

Then add this: each source file is compiled on its own, so a function that's declared, but defined nowhere, is a link error, not a compile error. Static libraries are copied in at the link; shared ones are loaded when the program starts.
</details>

## Next

CPP10 · Headers, Multiple Files, Namespaces & Modules: and the one line that makes your own variable ambiguous.
