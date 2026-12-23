# CPP05 · Loops

Episode 5 of *C++ Programming Course - Beginner to Advanced*. A countdown that never stops. `while`, `for`, `do`-`while` and the range-`for`; a loop counter's scope; reading input until it ends; `break` and `continue`; nested loops; which loop to pick; the off-by-one and stray-semicolon traps; why an `unsigned` counter is never below zero; stopping a loop that won't stop (Ctrl+C); and what a loop becomes in machine code (clang turned one into a formula).

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Sum of the digits

Read a number and print the sum of its digits: `1234` should print `10`. Decide how before you look.

<details>
<summary>The first try, and where it breaks</summary>

[`code/digits.cpp`](code/digits.cpp): `n % 10` is the last digit, `n /= 10` drops it, until nothing is left.

```cpp
#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    int sum = 0;
    while (n != 0) {
        sum += n % 10;
        n /= 10;
    }
    std::println("{}", sum);
}
```

```
$ ./digits
1234
10
$ ./digits
9045
18
$ ./digits
-1234
-10
```

For a negative number, the remainder keeps the minus sign (episode 3), so -1234 gives -10.
</details>

<details>
<summary>One solution</summary>

[`code/digits_fixed.cpp`](code/digits_fixed.cpp): make `n` positive first.

```cpp
#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    if (n < 0) {
        n = -n;
    }
    int sum = 0;
    while (n != 0) {
        sum += n % 10;
        n /= 10;
    }
    std::println("{}", sum);
}
```

```
$ ./digits
-1234
10
```

The loop runs once per digit: O(number of digits).
</details>

### 2 · Is it prime?

Read a number and say whether it's prime (bigger than 1, and divisible only by 1 and itself).

<details>
<summary>The first try: every divisor</summary>

[`code/prime_slow.cpp`](code/prime_slow.cpp) tries every `d` from 2 to n − 1: O(n). It's right, but for 1,000,000,007 it tries about a billion divisors.
</details>

<details>
<summary>One solution: stop at the square root</summary>

Divisors come in pairs (`d` and `n / d`), and one of each pair is at most √n, so checking up to the square root is enough. `d * d <= n` says that without floating point; `long long` keeps `d * d` from overflowing. [`code/prime.cpp`](code/prime.cpp):

```cpp
#include <iostream>
#include <print>

int main() {
    long long n = 0;
    std::cin >> n;
    bool prime = n >= 2;
    for (long long d = 2; d * d <= n; ++d) {
        if (n % d == 0) {
            prime = false;
            break;
        }
    }
    std::println("{} is {}", n, prime ? "prime" : "not prime");
}
```

```
$ ./prime
97
97 is prime
$ ./prime
91
91 is not prime
$ ./prime
2
2 is prime
$ ./prime
1
1 is not prime
```

O(√n): about 31,621 tries for 1,000,000,007. The timings on one laptop are in [`code/output_prime_runs.txt`](code/output_prime_runs.txt).
</details>

### 3 · Star patterns

Read `n` and print a triangle of stars with `n` rows, then a pyramid.

<details>
<summary>One solution</summary>

The outer loop picks the row; the inner loops say what goes in it. A triangle: `row` stars ([`code/triangle.cpp`](code/triangle.cpp)). A pyramid: `n - row` spaces, then `2 * row - 1` stars ([`code/pyramid.cpp`](code/pyramid.cpp)):

```cpp
#include <iostream>
#include <print>

int main() {
    int n = 0;
    std::cin >> n;
    for (int row = 1; row <= n; ++row) {
        for (int i = 0; i < n - row; ++i) {
            std::print(" ");
        }
        for (int i = 0; i < 2 * row - 1; ++i) {
            std::print("*");
        }
        std::println();
    }
}
```

```
$ ./triangle
4
*
**
***
****
$ ./pyramid
4
   *
  ***
 *****
*******
```
</details>

## Interview corner

**Two loops: `i` from 0 to n, and `j` from `i` to n. For n = 1000, how many times does the inner line run? What happens when n doubles?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The inner loop runs n times, then n − 1, … down to 1: n(n + 1) / 2, so 500,500 for n = 1000. Doubling n means about four times the work: O(n²). [`code/count.cpp`](code/count.cpp):

```
$ ./count
n = 1000: 500500
n = 2000: 2001000
n = 4000: 8002000
```
</details>

## Next

CPP06 · Functions: and why a swap function can run without swapping anything.
