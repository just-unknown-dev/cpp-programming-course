# CPP02 · Variables, Types & `sizeof`

Episode 2 of *C++ Programming Course - Beginner to Advanced*. What a variable is; five everyday types (`int`, `double`, `char`, `bool`, `long long`) and how many bytes each takes; where variables live (addresses, the stack, their bytes in gdb); ranges; brace initialization and narrowing; `auto`; `const` and `constexpr`; and why the biggest `int` plus one goes negative: two's complement, undefined behavior, and the sanitizer that catches it.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Swap two values

`int a = 3, b = 7;` Swap them, so `a` is 7 and `b` is 3. Decide how before you look.

<details>
<summary>The first idea, and why it fails</summary>

[`code/swap_wrong.cpp`](code/swap_wrong.cpp):

```cpp
#include <print>

int main() {
    int a = 3, b = 7;
    a = b;
    b = a;
    std::println("a = {}, b = {}", a, b);
}
```

```
$ ./swap_wrong
a = 7, b = 7
```

The moment `a = b;` runs, the 3 is gone, so `b = a;` copies the 7 back.
</details>

<details>
<summary>One solution</summary>

[`code/swap.cpp`](code/swap.cpp): keep the 3 in a temporary first, then use the standard library's `std::swap`, which does the same:

```cpp
#include <print>
#include <utility>

int main() {
    int a = 3, b = 7;
    int temp = a;
    a = b;
    b = temp;
    std::println("a = {}, b = {}", a, b);
    std::swap(a, b);
    std::println("a = {}, b = {}", a, b);
}
```

```
$ ./swap
a = 7, b = 3
a = 3, b = 7
```

Three assignments: O(1) time and one extra `int`.
</details>

### 2 · The middle of two numbers

`int low = 2'000'000'000, high = 2'100'000'000;` Print the number halfway between them, without overflow.

<details>
<summary>Three ways, and their runs</summary>

[`code/midpoint.cpp`](code/midpoint.cpp):

```cpp
#include <numeric>
#include <print>

int main() {
    int low = 2'000'000'000, high = 2'100'000'000;
    std::println("{}", (low + high) / 2);
    std::println("{}", low + (high - low) / 2);
    std::println("{}", std::midpoint(low, high));
}
```

```
$ ./midpoint
-97483648
2050000000
2050000000
```

`low + high` is 4,100,000,000, which doesn't fit in an `int` (its maximum is 2,147,483,647): that's signed overflow, undefined behavior, and `-fsanitize=undefined` reports it ([`code/output_midpoint_ubsan.txt`](code/output_midpoint_ubsan.txt)). `low + (high - low) / 2` only ever adds half the distance to `low`, so it always fits. Since C++20, `std::midpoint` (in `<numeric>`) does it for you.

The same bug sat in the JDK's binary search for about nine years: Joshua Bloch, [Nearly All Binary Searches and Mergesorts are Broken](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/) (2006).
</details>

## Interview corner

**Is an `int` always 4 bytes?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

No. The standard only guarantees minimums: `sizeof(char)` is 1 by definition, `int` is at least 16 bits, `long` at least 32 and `long long` at least 64 ([cppreference, fundamental types](https://en.cppreference.com/w/cpp/language/types)). The rest is up to the platform: on 64-bit Linux and macOS (LP64) `int` is 4 bytes and `long` 8; on 64-bit Windows (LLP64) `long` is 4 ([Microsoft, data type ranges](https://learn.microsoft.com/en-us/cpp/cpp/data-type-ranges)).

When the exact size matters, say so with the fixed-width types from `<cstdint>` ([`code/fixed_width.cpp`](code/fixed_width.cpp)):

```
$ ./fixed_width
int32_t 4
int64_t 8
uint8_t 1
```

In thirty seconds: no, only minimums are guaranteed, `int` is 4 bytes on today's common platforms, and when the size matters, use `std::int32_t` / `std::int64_t`.
</details>

## Next

CPP03 · Operators, Input & Output: and why `5 / 2` is 2.
