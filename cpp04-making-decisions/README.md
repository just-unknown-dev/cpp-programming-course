# CPP04 · Making Decisions: `if`, `switch` & Logic

Episode 4 of *C++ Programming Course - Beginner to Advanced*. A guessing game where every guess wins, and the one-character bug behind it. `if`, `else if` and `else` (and why their order matters); the six comparisons (and why not to compare doubles with `==`); `&&`, `||` and `!`, and short-circuiting; an `if` with its own variable (C++17); checking that a read worked; `=` vs `==`; braces; `switch`, `break` and falling through; the conditional operator `?:`; and what an `if` becomes in machine code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · FizzBuzz (for one number)

Read a number. Print `Fizz` if it's a multiple of 3, `Buzz` if it's a multiple of 5, `FizzBuzz` if it's a multiple of both, and otherwise the number itself. Decide how before you look.

<details>
<summary>The first try, and why it fails</summary>

[`code/fizz_first.cpp`](code/fizz_first.cpp) checks 3, then 5, then both:

```cpp
#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    if (n % 3 == 0) {
        std::println("Fizz");
    } else if (n % 5 == 0) {
        std::println("Buzz");
    } else if (n % 15 == 0) {
        std::println("FizzBuzz");
    } else {
        std::println("{}", n);
    }
}
```

```
$ ./fizz_first
9
Fizz
$ ./fizz_first
10
Buzz
$ ./fizz_first
15
Fizz
```

15 is a multiple of 3, and the first true branch wins, so the `% 15` check is never reached.
</details>

<details>
<summary>One solution</summary>

[`code/fizzbuzz.cpp`](code/fizzbuzz.cpp): the most specific check first.

```cpp
#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    if (n % 15 == 0) {
        std::println("FizzBuzz");
    } else if (n % 3 == 0) {
        std::println("Fizz");
    } else if (n % 5 == 0) {
        std::println("Buzz");
    } else {
        std::println("{}", n);
    }
}
```

```
$ ./fizzbuzz
15
FizzBuzz
$ ./fizzbuzz
9
Fizz
$ ./fizzbuzz
10
Buzz
$ ./fizzbuzz
7
7
```

A few remainders: O(1). (Episode 5 runs it for every number from 1 to 15, with a loop.)
</details>

### 2 · Is it a leap year?

A year is a leap year if it's divisible by 4, except years divisible by 100, unless they're also divisible by 400. Write one condition for it.

<details>
<summary>The first try, and why it fails</summary>

[`code/leap_first.cpp`](code/leap_first.cpp) checks 4 alone:

```cpp
#include <iostream>
#include <print>

int main() {
    int year = 0;
    std::cin >> year;
    bool leap = year % 4 == 0;
    std::println("{}: {}", year, leap ? "leap" : "not leap");
}
```

```
$ ./leap_first
2024
2024: leap
$ ./leap_first
1900
1900: leap
```

1900 wasn't a leap year.
</details>

<details>
<summary>One solution</summary>

[`code/leap.cpp`](code/leap.cpp): divisible by 4 and not by 100, or divisible by 400.

```cpp
#include <iostream>
#include <print>

int main() {
    int year = 0;
    std::cin >> year;
    bool leap = (year % 4 == 0 && year % 100 != 0)
             || year % 400 == 0;
    std::println("{}: {}", year, leap ? "leap" : "not leap");
}
```

```
$ ./leap
2024
2024: leap
$ ./leap
1900
1900: not leap
$ ./leap
2000
2000: leap
$ ./leap
2026
2026: not leap
```

O(1).
</details>

## Interview corner

**`int a = 5, b = 4, c = 3;` What does `a > b > c` print?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

`false`. Comparisons group from left to right, so it's `(a > b) > c`: `5 > 4` is `true`, `true` becomes `1` in arithmetic, and `1 > 3` is `false`. Write `a > b && b > c`. Both compilers flag it ([`code/chain.cpp`](code/chain.cpp)); clang++ 23 even stops with an error:

```
$ g++ -std=c++23 -Wall -o chain chain.cpp
chain.cpp: In function 'int main()':
chain.cpp:5:26: warning: comparisons like 'X<=Y<=Z' do not have their mathematical meaning [-Wparentheses]
    5 |     std::println("{}", a > b > c);
      |                        ~~^~~
$ ./chain
false
true
$ clang++ -std=c++23 -stdlib=libc++ -Wall -o chain chain.cpp
chain.cpp:5:30: error: chained comparison 'X > Y > Z' does not behave the same as a mathematical expression [-Wparentheses]
    5 |     std::println("{}", a > b > c);
      |                              ^
1 error generated.
```
</details>

## Next

CPP05 · Loops: `while`, `for` and `do`, and the countdown that never stops.
