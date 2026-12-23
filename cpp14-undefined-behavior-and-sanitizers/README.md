# CPP14 · Undefined Behavior & Sanitizers

Episode 14 of *C++ Programming Course - Beginner to Advanced*. A guest list with four numbers. Is 99 one of them? No. Build the same file with optimization, and now it's yes. Undefined behavior as a promise you make to the compiler, and what it does with it; `x + 1 > x`; a loop that never ends; a `bool` nobody set; implementation-defined, unspecified and undefined; what the warnings catch; UBSan and ASan, how to read their reports, and what they miss; sanitizers in your tests, and what they cost; the library's own checks; and overflow checks in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

Most of these programs are broken on purpose. What they print is what these compilers did on one machine; another compiler, version, option or day can give something else.

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

Is it undefined, or not? Decide before you look.

### 1 · Take one off

An `unsigned int` is 0, and we take one off. [`code/quiz/lives.cpp`](code/quiz/lives.cpp):

```cpp
#include <print>

int main() {
    unsigned int lives = 0;
    --lives;
    std::println("{}", lives);
}
```

<details>
<summary>The answer</summary>

Fine. An `unsigned int` wraps around, and that's a rule. No report:

```
$ g++ -std=c++23 -g -fsanitize=address,undefined -o lives lives.cpp
$ ./lives
4294967295
```
</details>

### 2 · A big total

We add two `int`s, two billion and one billion, and store the sum in a `long long`. [`code/quiz/total.cpp`](code/quiz/total.cpp):

```cpp
#include <print>

int main() {
    int a = 2'000'000'000;
    int b = 1'000'000'000;
    long long total = a + b;
    std::println("{}", total);
}
```

<details>
<summary>The answer</summary>

Undefined. Two `int`s are added as `int`s, so the sum overflows before the `long long` gets it. UBSan reports it:

```
$ g++ -std=c++23 -g -fsanitize=address,undefined -o total total.cpp
$ ./total
total.cpp:6:25: runtime error: signed integer overflow: 2000000000 + 1000000000 cannot be represented in type 'int'
-1294967296
```
</details>

### 3 · Index nine of three

A vector has three scores, and we ask `.at` for index 9. [`code/quiz/ninth.cpp`](code/quiz/ninth.cpp):

```cpp
#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {72, 85, 90};
    int score = scores.at(9);
    std::println("{}", score);
}
```

<details>
<summary>The answer</summary>

Fine. `.at` checks the index, and stops the program with an error, as promised. (It throws a `std::out_of_range`, and nobody catches it.)

```
$ g++ -std=c++23 -g -fsanitize=address,undefined -o ninth ninth.cpp
$ ./ninth
terminate called after throwing an instance of 'std::out_of_range'
  what():  vector::_M_range_check: __n (which is 9) >= this->size() (which is 3)
Aborted
```
</details>

### 4 · Room for ten

An empty vector reserves room for ten, and we store a 7 at index 0. [`code/quiz/room.cpp`](code/quiz/room.cpp):

```cpp
#include <print>
#include <vector>

int main() {
    std::vector<int> scores;
    scores.reserve(10);
    scores[0] = 7;
    std::println("{}", scores[0]);
}
```

<details>
<summary>The answer</summary>

Undefined. The vector has room for ten items, but it holds none, so there is no index 0. With `g++`, it prints 7, and even ASan is quiet, because that memory really is ours. The library's own check catches it:

```
$ g++ -std=c++23 -O2 -o room room.cpp
$ ./room
7
$ g++ -std=c++23 -g -fsanitize=address,undefined -O2 -o room room.cpp
$ ./room
7
$ g++ -std=c++23 -O2 -D_GLIBCXX_ASSERTIONS -o room room.cpp
$ ./room
/usr/local/include/c++/16.2.0/bits/stl_vector.h:1253: constexpr std::vector< <template-parameter-1-1>, <template-parameter-1-2> >::reference std::vector< <template-parameter-1-1>, <template-parameter-1-2> >::operator[](size_type) [with _Tp = int; _Alloc = std::allocator<int>; reference = int&; size_type = long unsigned int]: Assertion '__n < this->size()' failed.
Aborted (core dumped)
```

`clang++`'s ASan, with its own library, reports it, too, as a `container-overflow`: [`code/output_quiz_room_clang.txt`](code/output_quiz_room_clang.txt).
</details>

### 5 · A reference to the first score

We take a reference to the first of three scores, push back one more, and read the reference. [`code/quiz/first.cpp`](code/quiz/first.cpp):

```cpp
#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {72, 85, 90};
    int& first = scores[0];
    scores.push_back(64);
    int score = first;
    std::println("{}", score);
}
```

<details>
<summary>The answer</summary>

Undefined. The vector was full, so `push_back` moved everything to a bigger block, and the reference still points into the old one. ASan calls that `heap-use-after-free`, and shows the line that freed it, our `push_back`. The rows that matter ([`code/output_quiz_first_san.txt`](code/output_quiz_first_san.txt) has all of them):

```
$ g++ -std=c++23 -g -fsanitize=address,undefined -o first first.cpp
$ ./first
...
==787==ERROR: AddressSanitizer: heap-use-after-free on address 0x77dff93e0010 at pc 0x0000004059fe bp 0x7ffe302cde70 sp 0x7ffe302cde68
READ of size 4 at 0x77dff93e0010 thread T0
    #0 0x0000004059fd in main /cpp14/first.cpp:8
...
freed by thread T0 here:
...
    #9 0x000000405978 in main /cpp14/first.cpp:7
...
SUMMARY: AddressSanitizer: heap-use-after-free /cpp14/first.cpp:8 in main
...
```

Without the sanitizers, it prints whatever is there now ([`code/output_quiz_first.txt`](code/output_quiz_first.txt), different in every run).
</details>

## Interview corner

**What is undefined behavior, and why does C++ have it?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

Undefined behavior means that the standard puts no requirements on what your program does. You get it from mistakes like reading past the end of an array, or overflowing an `int`. The program may crash, print nonsense, or look fine.

Why have it? Mostly for speed. Checking every index and every addition costs time, so C++ doesn't. And the compiler may assume that it never happens, and build faster code on that. The price is silent bugs. So turn on the warnings, and run your tests with ASan and UBSan.

And it can affect the whole program, not only that line.
</details>

## Next

CPP15 · Project: Text Stats CLI: a real command-line tool, with files, tests, and everything from this act.
