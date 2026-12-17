# CPP03 · Operators, Input & Output

Episode 3 of *C++ Programming Course - Beginner to Advanced*. Why 45 out of 50 comes out as 0%: integer division and the remainder operator `%` (with negative numbers, and dividing by zero); `static_cast`; which operator goes first; `+=` and friends, `i++` and `++i`, and changing a variable twice in one expression; formatting output with `std::println`; reading input with `std::cin` and `std::getline` (and the leftover-Enter trap); and the two lines of fast I/O for online judges, with `std::endl` vs `'
'`, measured.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Seconds to hours, minutes and seconds

Read a number of seconds and print it as `hh:mm:ss`: `3725` should print `01:02:05`. Decide how before you look.

<details>
<summary>The first idea, and why it fails</summary>

[`code/hms_first.cpp`](code/hms_first.cpp):

```cpp
#include <iostream>
#include <print>

int main() {
    int total = 0;
    std::cin >> total;
    int h = total / 3600;
    int m = total / 60;
    int s = total % 60;
    std::println("{:02}:{:02}:{:02}", h, m, s);
}
```

```
$ ./hms_first
3725
01:62:05
```

`total / 60` counts every minute, including the 60 that are already in the hour.
</details>

<details>
<summary>One solution</summary>

[`code/hms.cpp`](code/hms.cpp): take the remainder after the hours first (`total % 3600`), then divide by 60. `%` and `/` are on the same level, so `total % 3600 / 60` groups from left to right: `(total % 3600) / 60`. `{:02}` pads each part to two digits.

```cpp
#include <iostream>
#include <print>

int main() {
    int total = 0;
    std::cin >> total;
    int h = total / 3600;
    int m = total % 3600 / 60;
    int s = total % 60;
    std::println("{:02}:{:02}:{:02}", h, m, s);
}
```

```
$ ./hms
3725
01:02:05
$ ./hms
86399
23:59:59
```

A few divisions and remainders: O(1) time and space.
</details>

### 2 · Is n odd?

Write a test that says both 7 and -7 are odd.

<details>
<summary>The classic answer, and why it fails</summary>

`n % 2 == 1` works for 7, but `-7 % 2` is `-1`: in C++ the remainder takes the sign of the left side, so -7 comes out "not odd". [`code/parity.cpp`](code/parity.cpp):

```cpp
#include <print>

int main() {
    int a = 7, b = -7;
    std::println("{} {}", a % 2, b % 2);
    std::println("{} {}", a % 2 == 1, b % 2 == 1);
    std::println("{} {}", a % 2 != 0, b % 2 != 0);
    std::println("{} {}", (a & 1) != 0, (b & 1) != 0);
    std::println("{:b}", static_cast<unsigned>(b));
}
```

```
$ ./parity
1 -1
true false
true true
true true
11111111111111111111111111111001
```

Two fixes: `n % 2 != 0`, or look at the last bit with `(n & 1) != 0`. Odd numbers end in a 1 bit, negative ones too (two's complement: the last line is -7's 32 bits).
</details>

<details>
<summary>Careful with the parentheses</summary>

`==` binds tighter than `&`, so `n & 1 == 0` means `n & (1 == 0)`, which is always 0 ([`code/parity_bug.cpp`](code/parity_bug.cpp)). `-Wall` warns you:

```
$ g++ -std=c++23 -Wall -o parity_bug parity_bug.cpp
parity_bug.cpp: In function 'int main()':
parity_bug.cpp:5:23: warning: suggest parentheses around comparison in operand of '&' [-Wparentheses]
    5 |     bool even = n & 1 == 0;
      |                     ~~^~~~
$ ./parity_bug
false
```

Both fixes are O(1).
</details>

## Interview corner

**Which is faster: `i++` or `++i`?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

For an `int`, neither: when the result isn't used, the compiler makes the same machine code for both, with and without optimization ([`code/incr_asm.cpp`](code/incr_asm.cpp), [`code/output_incr_asm_O2.txt`](code/output_incr_asm_O2.txt), [`code/output_incr_asm_O0.txt`](code/output_incr_asm_O0.txt)):

```
<post(int&)>:
	add    DWORD PTR [rdi],0x1
	ret
	data16 cs nop WORD PTR [rax+rax*1+0x0]
	nop

<pre(int&)>:
	add    DWORD PTR [rdi],0x1
	ret
```

(The `nop` lines after `post` are padding between the two functions, not part of it.) The difference is with objects such as iterators: `i++` has to keep a copy of the old value to give back, and copying can cost something; `++i` doesn't. So prefer `++i` when you don't need the old value.
</details>

## Next

CPP04 · Making Decisions: `if`, `switch` & Logic: and the one-character bug that makes an `if` always true.
