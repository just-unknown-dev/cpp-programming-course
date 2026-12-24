# CPP18 · References & const

Episode 18 of *C++ Programming Course - Beginner to Advanced*. Ada has 40 points, Ben has 50, and both get a bonus of 5. The best score is 55. Build the same file with optimization, and it's 0: there's one character too many. A reference as a second name that never moves; reference or pointer; `const` as a promise that the compiler checks; why a `const&` takes anything; pointers and `const`, read from right to left; const-correctness; references to something that's already gone, and how long a temporary lives; when it's fine to return a reference; `auto` and `auto&`; what a reference costs; and `const_cast` in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

Some of these programs are broken on purpose. What they print is what these compilers did on one machine; another compiler, version, option or day can give something else.

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Read these aloud

Five declarations, named `one` to `five`. Read them aloud, from right to left. The first: `one` is a reference, to an `int` that's `const`. The last five lines try to change the score through each of them. Which ones can? And which ones could move to another score? [`code/quiz/declarations.cpp`](code/quiz/declarations.cpp):

```cpp
int main() {
    int ada = 40;
    const int& one = ada;
    int* const two = &ada;
    const int* three = &ada;
    int const* four = &ada;
    const int* const five = &ada;

    one = 45;
    *two = 45;
    *three = 45;
    *four = 45;
    *five = 45;
}
```

<details>
<summary>The answer</summary>

- `two` is a `const` pointer, to an `int`.
- `three` is a pointer, to an `int` that's `const`.
- `four` is the same as `three`: its `const` is still left of the star.
- `five` has both: a `const` pointer, to an `int` that's `const`.

Who can change the score? Only `two`. `g++` refuses the other four:

```
$ g++ -std=c++23 -c declarations.cpp
declarations.cpp: In function 'int main()':
declarations.cpp:9:9: error: assignment of read-only reference 'one'
    9 |     one = 45;
      |     ~~~~^~~~
declarations.cpp:11:12: error: assignment of read-only location '* three'
   11 |     *three = 45;
      |     ~~~~~~~^~~~
declarations.cpp:12:11: error: assignment of read-only location '* four'
   12 |     *four = 45;
      |     ~~~~~~^~~~
declarations.cpp:13:11: error: assignment of read-only location '*(const int*)five'
   13 |     *five = 45;
      |     ~~~~~~^~~~
```

Who can move to another score? `three` and `four`. A reference never moves, and `two` and `five` are `const` themselves ([`code/quiz/switch.cpp`](code/quiz/switch.cpp)):

```
$ g++ -std=c++23 -c switch.cpp
switch.cpp: In function 'int main()':
switch.cpp:9:9: error: assignment of read-only variable 'two'
    9 |     two = &ben;
      |     ~~~~^~~~~~
switch.cpp:12:10: error: assignment of read-only variable 'five'
   12 |     five = &ben;
      |     ~~~~~^~~~~~
```
</details>

### 2 · Which one dangles?

The function `longer` takes two words by `const` reference, and returns a reference to the longer one. Call one gets two variables. Call two gets a variable and a text in quotes, and prints the answer right there. Call three does the same, but keeps the reference, and prints it one line later. Which one dangles? [`code/quiz/longer.cpp`](code/quiz/longer.cpp):

```cpp
#include <print>
#include <string>

const std::string& longer(const std::string& a,
                          const std::string& b) {
    return a.size() >= b.size() ? a : b;
}

int main() {
    std::string ada = "Ada";
    std::string grace = "Grace";

    const std::string& one = longer(ada, grace);
    std::println("one: {}", one);
    std::println("two: {}", longer(ada, "Barbara"));
    const std::string& three = longer(ada, "Barbara");
    std::println("three: {}", three);
}
```

<details>
<summary>The answer</summary>

Call three.

Call one is safe: both words are variables in `main`. Call two is safe too: the text becomes a temporary string, and it's printed before the semicolon. Call three prints it after the semicolon, and by then, the temporary is gone. That's undefined behavior. `g++` warns, and on this machine, the right word still comes out:

```
$ g++ -std=c++23 -Wall -Wextra -o longer longer.cpp
longer.cpp: In function 'int main()':
longer.cpp:16:24: warning: possibly dangling reference to a temporary [-Wdangling-reference]
   16 |     const std::string& three = longer(ada, "Barbara");
      |                        ^~~~~
longer.cpp:16:44: note: 'const std::string' {aka 'const std::__cxx11::basic_string<char>'} temporary created here
   16 |     const std::string& three = longer(ada, "Barbara");
      |                                            ^~~~~~~~~
$ ./longer
one: Grace
two: Barbara
three: Barbara
```

ASan stops it. The rows that matter ([`code/output_quiz_longer_asan.txt`](code/output_quiz_longer_asan.txt) has all of them):

```
$ g++ -std=c++23 -g -fsanitize=address -o longer longer.cpp
$ ./longer
one: Grace
two: Barbara
...
==341==ERROR: AddressSanitizer: stack-use-after-scope on address 0x75c0be1f0180 at pc 0x000000407fd5 bp 0x7fff13e270c0 sp 0x7fff13e270b8
READ of size 8 at 0x75c0be1f0180 thread T0
...
    #8 0x000000404c78 in main /cpp18/longer.cpp:17
...
SUMMARY: AddressSanitizer: stack-use-after-scope /cpp18/longer.cpp:17 in main
...
```

Store the result in a `std::string`, and it's safe ([`code/quiz/longer_fixed.cpp`](code/quiz/longer_fixed.cpp)):

```cpp
#include <print>
#include <string>

const std::string& longer(const std::string& a,
                          const std::string& b) {
    return a.size() >= b.size() ? a : b;
}

int main() {
    std::string ada = "Ada";
    std::string three = longer(ada, "Barbara");
    std::println("three: {}", three);
}
```

```
$ ./longer
three: Barbara
```
</details>

## Interview corner

**Pointer or reference: what's the difference? And when do you use which?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

A reference is another name for something that already exists. You set it once, it can't move, and it can't be null. A pointer is a variable of its own, which holds an address. It can change, and it can be `nullptr`, so you check it first.

Speed isn't the difference: in a function call, both usually come down to an address. I use a reference by default, and a `const` one if I only read. I use a pointer when there may be nothing there, or when it has to change.

And with both, I ask: will it still be there when I look?
</details>

## Next

CPP19 · Dynamic Memory: new, delete & What Goes Wrong: a program that gives the right answer every time, and uses a little more memory every time.
