# CPP06 · Functions

Episode 6 of *C++ Programming Course - Beginner to Advanced*. A swap function that compiles without a warning, runs, and swaps nothing. Return type, parameters and body; returning early; `void` and scope; why parameters are copies; references and `const&` (and what copying costs); declaring before use; default arguments; overloading; a path with no `return`; what a call becomes in machine code; and recursion, including the crash when there's no base case.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Greatest common divisor

Write a function that finds the greatest common divisor of two numbers: the biggest number that divides both. For 48 and 36, it's 12. Decide how before you look.

<details>
<summary>The first try, and why it's slow</summary>

[`code/gcd_slow.cpp`](code/gcd_slow.cpp) starts at the smaller number and counts down until something divides both:

```cpp
#include <print>

int gcd(int a, int b, int& steps) {
    int d = a < b ? a : b;
    while (a % d != 0 || b % d != 0) {
        --d;
        ++steps;
    }
    return d;
}

int main() {
    int steps = 0;
    int d = gcd(48, 36, steps);
    std::println("{} after {} steps", d, steps);
    steps = 0;
    d = gcd(1'836'311'903, 1'134'903'170, steps);
    std::println("{} after {} steps", d, steps);
}
```

```
$ ./gcd_slow
12 after 24 steps
1 after 1134903169 steps
```

It's right, and for 48 and 36 it's quick. The second pair is over a billion each, and only 1 divides both, so it counts all the way down.
</details>

<details>
<summary>One solution: Euclid's</summary>

Think of a floor of 48 by 36, and look for the biggest square tile that fits it exactly. Cut off a square of 36: a tile that fits the square and the strip that's left (12 by 36) fits the whole floor. Three squares of 12 fill the strip, so the answer is 12. In code: `gcd(a, b)` is `gcd(b, a % b)`, until `b` is 0. [`code/gcd.cpp`](code/gcd.cpp):

```cpp
#include <print>

int gcd(int a, int b, int& steps) {
    if (b == 0) return a;
    ++steps;
    return gcd(b, a % b, steps);
}

int main() {
    int steps = 0;
    int d = gcd(48, 36, steps);
    std::println("{} after {} steps", d, steps);
    steps = 0;
    d = gcd(1'836'311'903, 1'134'903'170, steps);
    std::println("{} after {} steps", d, steps);
}
```

```
$ ./gcd
12 after 2 steps
1 after 44 steps
```

`steps` is a reference, so the function can count for `main`. The second pair was picked to be hard for Euclid, and it still takes only 44 steps. In real code, `std::gcd` from `<numeric>` does this.
</details>

### 2 · The last three digits of a huge power

2 to the power of 1,000,000,000 has 301,029,996 digits. Find the last three, with fewer than fifty multiplications.

<details>
<summary>The first try: multiply a billion times</summary>

After every multiplication, `% 1000` keeps only the last three digits. That's safe: the digits we drop can't change the last three. [`code/power_slow.cpp`](code/power_slow.cpp):

```cpp
#include <print>

int power(int base, int exp, int& count) {
    int result = 1;
    for (int i = 0; i < exp; ++i) {
        result = result * base % 1000;
        ++count;
    }
    return result;
}

int main() {
    int count = 0;
    int last = power(2, 1'000'000'000, count);
    std::println("{}, {} multiplications", last, count);
}
```

```
$ ./power_slow
376, 1000000000 multiplications
```

Right, but it's one multiplication for every step of the power: O(n).
</details>

<details>
<summary>One solution: square your way up</summary>

2 to the 10 is 2 to the 5, times itself. So work out 2 to half the power, once, and multiply it by itself; if the power is odd, multiply by 2 once more. [`code/power.cpp`](code/power.cpp):

```cpp
#include <print>

int power(int base, int exp, int& count) {
    if (exp == 0) return 1;
    int half = power(base, exp / 2, count);
    int result = half * half % 1000;
    ++count;
    if (exp % 2 == 1) {
        result = result * base % 1000;
        ++count;
    }
    return result;
}

int main() {
    int count = 0;
    int last = power(2, 1'000'000'000, count);
    std::println("{}, {} multiplications", last, count);
}
```

```
$ ./power
376, 43 multiplications
```

The same three digits, with 43 multiplications: a billion halves to zero in thirty steps. O(log n).
</details>

## Interview corner

**`void change(int a, int& b)` sets `a` to 10 and `b` to 20. `x` is 1 and `y` is 2; after `change(x, y)`, what does the program print? And when do you use which kind of parameter?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

`1 20`. `a` is a copy of `x`, so `x` stays 1. `b` is another name for `y`, so `y` becomes 20. [`code/change.cpp`](code/change.cpp):

```cpp
#include <print>

void change(int a, int& b) {
    a = 10;
    b = 20;
}

int main() {
    int x = 1, y = 2;
    change(x, y);
    std::println("{} {}", x, y);
}
```

```
$ ./change
1 20
```

Which one when: by value for small things like an `int`, or when you want your own copy; by `const&` for big things you only read; by `&` when the function has to change the caller's variable. And if there's only one result, return it.
</details>

## Next

CPP07 · Arrays, Vectors & Strings: and what happens when you read the sixth item of five.
