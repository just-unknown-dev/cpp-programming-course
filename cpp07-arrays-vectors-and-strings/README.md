# CPP07 · Arrays, Vectors & Strings

Episode 7 of *C++ Programming Course - Beginner to Advanced*. Five scores in a list, and the program prints a sixth. `std::vector`, `push_back` and `std::array`; the range-`for` by value, `&` and `const&`; how an index finds its item; `[]` vs `.at()`; `size` and `empty`; a vector as a parameter; grids; how a vector grows by moving to a bigger block; `std::string`, `find` and `substr`; `std::string_view`; and the C arrays and C strings you'll meet in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Reverse a string

`stressed` should become `desserts`. Decide how before you look.

<details>
<summary>One solution</summary>

Two indexes, one at each end. Swap the two letters, step towards the middle, and stop when the indexes meet or cross: 8 letters take 4 swaps. [`code/reverse.cpp`](code/reverse.cpp):

```cpp
#include <print>
#include <string>
#include <utility>

std::string reversed(std::string s) {
    int left = 0;
    int right = static_cast<int>(s.size()) - 1;
    while (left < right) {
        std::swap(s[left], s[right]);
        ++left;
        --right;
    }
    return s;
}

int main() {
    std::println("{}", reversed("stressed"));
}
```

```
$ ./reverse
desserts
```

`right` is an `int` on purpose: for an empty string it starts at -1, and the loop never runs. The parameter is a copy on purpose, too: the caller's string stays as it was. O(n).
</details>

### 2 · Is it a palindrome?

A palindrome reads the same in both directions. Ignore spaces, capitals and punctuation, so `A man, a plan, a canal: Panama` is one.

<details>
<summary>One solution</summary>

The same two indexes. Skip what isn't a letter or a digit, and compare the rest in lower case; the first difference means no. [`code/palindrome.cpp`](code/palindrome.cpp):

```cpp
#include <cctype>
#include <iostream>
#include <print>
#include <string>
#include <string_view>

bool is_palindrome(std::string_view s) {
    int left = 0;
    int right = static_cast<int>(s.size()) - 1;
    while (left < right) {
        unsigned char a = s[left];
        unsigned char b = s[right];
        if (!std::isalnum(a)) { ++left; continue; }
        if (!std::isalnum(b)) { --right; continue; }
        if (std::tolower(a) != std::tolower(b)) {
            return false;
        }
        ++left;
        --right;
    }
    return true;
}

int main() {
    std::string line;
    std::getline(std::cin, line);
    std::println("{}", is_palindrome(line));
}
```

```
$ ./palindrome
Never odd or even
true
$ ./palindrome
A man, a plan, a canal: Panama
true
$ ./palindrome
Almost a palindrome
false
```

The two indexes pass each character once, and nothing is copied: O(n) time, O(1) space.
</details>

### 3 · Two sum

You have 100 to spend, and the costs are 35, 20, 45, 65 and 10. Which two add up to exactly 100? Write it for any list and any total.

<details>
<summary>One solution: try every pair</summary>

`j` starts at `i + 1`, so nothing is paired with itself, and no pair is tried twice. [`code/two_sum.cpp`](code/two_sum.cpp):

```cpp
#include <print>
#include <vector>

void find_pair(const std::vector<int>& costs, int total) {
    for (std::size_t i = 0; i < costs.size(); ++i) {
        for (std::size_t j = i + 1; j < costs.size(); ++j) {
            if (costs[i] + costs[j] == total) {
                std::println("{} + {}", costs[i], costs[j]);
                return;
            }
        }
    }
    std::println("no pair");
}

int main() {
    find_pair({35, 20, 45, 65, 10}, 100);
    find_pair({35, 20, 45, 65, 10}, 50);
}
```

```
$ ./two_sum
35 + 65
no pair
```

`std::size_t` is the type that `size()` returns. With an `int`, `g++ -Wall` warns ([`code/output_int_index.txt`](code/output_int_index.txt)).

Every pair: O(n²). Episode 33 does it in a single pass.
</details>

## Interview corner

**What does `push_back` do when the vector is full, and why do we still call it fast?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The vector gets a bigger block, moves every item over, and frees the old one, so that one call is linear. But the capacity doubles each time (with GCC's library and with Clang's), so such calls get rarer and rarer. Counting the moved items for 1,000 pushes ([`code/moves.cpp`](code/moves.cpp)):

```
$ ./moves
1023 items moved
```

If the vector only ever made room for one more ([`code/moves_by_one.cpp`](code/moves_by_one.cpp)):

```
$ ./moves_by_one
499500 items moved
```

So on average, `push_back` takes constant time: amortized constant. And after the items have moved, references you took before are no longer valid.
</details>

## Next

CPP08 · Project: The Terminal Quiz Game: and why random numbers can come out the same every single time.
