# CPP12 · Debugging: Reading Errors & Using a Debugger

Episode 12 of *C++ Programming Course - Beginner to Advanced*. "Segmentation fault": no file, no line, no clue. Two commands in a debugger find the line. Reading the first error first, and a wall of template errors; `-g`, and `run` and `bt` in gdb; a debug build against an optimized one; a method for wrong answers; a print to `stderr`; `break`, `next`, `step` and `info locals`; a watchpoint that catches the line that changes a variable; how a breakpoint works; `assert`; and the same tools in lldb, VS Code and Visual Studio.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

Three broken programs, and each one needs a different tool.

### 1 · Zero above eighty

How many scores are above 80? There are two, 85 and 90, and the program says zero. Which tool would you ask first?

[`code/above.cpp`](code/above.cpp):

```cpp
#include <print>

int main() {
    int count = 0;
    for (int score : {72, 85, 90, 64}) {
        if (score > 80) {
            count + 1;
        }
    }
    std::println("{} scores above 80", count);
}
```

```
$ ./above
0 scores above 80
```

<details>
<summary>One solution: a warning</summary>

Before you hunt for a bug, let the compiler look. With `-Wall`:

```
$ g++ -std=c++23 -Wall -o above above.cpp
above.cpp: In function 'int main()':
above.cpp:7:19: warning: statement has no effect [-Wunused-value]
    7 |             count + 1;
      |             ~~~~~~^~~
```

`count + 1` works out a number, and throws it away. It should be `count += 1` ([`code/above_fixed.cpp`](code/above_fixed.cpp)):

```
$ ./above
2 scores above 80
```
</details>

### 2 · Eighty-seven cents

How many coins make 87 cents? Take as many fifties as you can, then twenty-fives, tens and fives. The program says three coins, and three looks fine. What could it check for itself, to be sure?

[`code/coins.cpp`](code/coins.cpp):

```cpp
#include <print>

int main() {
    int left = 87, count = 0;
    for (int coin : {50, 25, 10, 5}) {
        count += left / coin;
        left %= coin;
    }
    std::println("87 cents: {} coins", count);
}
```

```
$ ./coins
87 cents: 3 coins
```

<details>
<summary>One solution: an assert</summary>

At the end, nothing should be left to pay. Write that down: `assert(left == 0);` ([`code/coins_assert.cpp`](code/coins_assert.cpp)), and the program stops:

```
$ ./coins
coins: coins_assert.cpp:10: int main(): Assertion `left == 0' failed.
Aborted (core dumped)
```

50 + 25 + 10 = 85, so two cents are left, and the list has no one-cent coin. Add it ([`code/coins_fixed.cpp`](code/coins_fixed.cpp)):

```
$ ./coins
87 cents: 5 coins
```
</details>

### 3 · The loop that never ends

Count the steps from 0 to 1, a tenth at a time. It should say 10, but it never finishes. Why doesn't the loop stop?

[`code/steps.cpp`](code/steps.cpp):

```cpp
#include <print>

int main() {
    int steps = 0;
    for (double x = 0.0; x != 1.0; x += 0.1) {
        ++steps;
    }
    std::println("{} steps", steps);
}
```

<details>
<summary>One solution: the debugger</summary>

Run it in gdb, and press Ctrl+C: that pauses the program. `print x` says that `x` is in the millions (the number is different every time). It went straight past 1. To see that moment, set a breakpoint with a condition:

```
$ g++ -std=c++23 -Wall -Wextra -g -o steps steps.cpp
$ gdb -q steps
...
(gdb) run
...
^C
...
(gdb) print x
$1 = 35558855.235750578
(gdb) break 6 if steps == 10
...
(gdb) run
...
Breakpoint 1, main () at steps.cpp:6
6	        ++steps;
(gdb) print x
$2 = 0.99999999999999989
...
```

Nearly 1, but not 1: doubles are rounded (episode 4). Count in whole numbers ([`code/steps_fixed.cpp`](code/steps_fixed.cpp)):

```cpp
#include <print>

int main() {
    int steps = 0;
    for (int cents = 0; cents < 100; cents += 10) {
        ++steps;
    }
    std::println("{} steps", steps);
}
```

```
$ ./steps
10 steps
```
</details>

## Interview corner

**How do you debug something you've never seen before?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

They want to hear a method, not luck.

1. Make it happen again, with the smallest input that still fails.
2. Read the message: the first error, or the backtrace, down to the first line that's ours.
3. If that's not enough, look for the moment when right turns into wrong. Pause halfway, and check the values. Still right? The bug comes later. Already wrong? It's earlier. Every check cuts the search in half.
4. Test one guess at a time.
5. Fix the cause, not only the symptom.
6. Add a test, so it can't come back unnoticed.
</details>

## Next

CPP13 · Testing Your Code: a function that passed every check we tried, and was still wrong.
