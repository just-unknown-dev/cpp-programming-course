# CPP17 · Pointers & Arrays

Episode 17 of *C++ Programming Course - Beginner to Advanced*. An array of five scores takes 20 bytes in `main`. Inside a function, the same array says 8, and the average comes out wrong. A pointer is a paper note with a locker number on it: `&` and `*`; `nullptr`, and checking before you follow; a function that returns a pointer, and `->`; why `p + 1` is the next element, not the next byte; what the square brackets do; why an array decays to a pointer when you pass it; `std::span`, which keeps the length; walking with two pointers; a pointer nobody set, and one step too far; and C strings and `argv` in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Reverse an array in place

Turn the scores 90, 72, 85, 64 and 99 back to front, in place: without a second array. Decide how before you look.

<details>
<summary>One solution</summary>

Two pointers: `left` on the first score, `right` on the last. Swap what's inside, then move both one step inwards. Stop when they meet, or cross: five scores take two swaps, and the middle one stays where it is. [`code/problems/reverse.cpp`](code/problems/reverse.cpp):

```cpp
#include <print>
#include <span>
#include <utility>

void reverse(std::span<int> scores) {
    if (scores.empty()) return;
    int* left = scores.data();
    int* right = left + scores.size() - 1;
    while (left < right) {
        std::swap(*left, *right);
        ++left;
        --right;
    }
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    reverse(scores);
    std::println("{}", scores);
}
```

```
$ ./reverse
[99, 64, 85, 72, 90]
```

An empty span has no last score, so the function checks that first. One walk through the array: O(n). In your own code, `std::ranges::reverse` does this.
</details>

### 2 · Two sum, sorted

In episode 7, we tried every pair. Now the costs are sorted, smallest first: 10, 20, 35, 45 and 65. Which two add up to 100? Find them in one pass.

<details>
<summary>One solution</summary>

Put `left` on the smallest cost, and `right` on the biggest. 10 + 65 is too small, and 65 is the biggest we have, so 10 can't be in any pair. Cross it out, and move `left` one step up. If a sum is too big, cross out the biggest instead, and move `right` down. [`code/problems/two_sum.cpp`](code/problems/two_sum.cpp):

```cpp
#include <print>
#include <span>

void find_pair(std::span<int> costs, int total) {
    if (costs.empty()) return;
    int* left = costs.data();
    int* right = left + costs.size() - 1;
    while (left < right) {
        int sum = *left + *right;
        std::println("{} + {} = {}", *left, *right, sum);
        if (sum == total) return;
        if (sum < total) ++left;
        else --right;
    }
    std::println("no pair");
}

int main() {
    int costs[5] = {10, 20, 35, 45, 65};
    find_pair(costs, 100);
}
```

```
$ ./two_sum
10 + 65 = 75
20 + 65 = 85
35 + 65 = 100
```

Every look crosses out one number, so it's O(n), and every pair is O(n²). For a thousand costs without a match ([`code/problems/two_sum_steps.cpp`](code/problems/two_sum_steps.cpp)):

```
$ ./two_sum_steps
every pair: 499500 looks
two pointers: 999 looks
```
</details>

## Interview corner

**What three numbers does this program print? And then: pointer or array, what's the difference?** Try answering out loud in thirty seconds. [`code/interview.cpp`](code/interview.cpp):

```cpp
#include <print>

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    int* p = scores;
    std::println("{}", *p++);
    std::println("{}", (*p)++);
    std::println("{}", *p);
}
```

<details>
<summary>A strong answer</summary>

```
$ ./interview
90
72
73
```

In line one, the `++` belongs to `p`. It moves the pointer to the next score, but hands back the old address, so the star finds 90. In line two, the parentheses say: follow the pointer first. So the `++` works on the score. It prints the old one, 72, and leaves 73 behind. Line three finds it. One moved the pointer, the other changed the score.

Pointer or array? An array is all its elements, side by side, and its size is part of its type. A pointer holds one address. Square brackets work on both. But pass an array to a function, and it decays to a pointer to its first element, and the length is lost. So I pass a `std::span`.
</details>

## Next

CPP18 · References & const: a program that prints 55, or 0 if you turn the optimizer on.
