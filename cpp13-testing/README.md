# CPP13 · Testing Your Code

Episode 13 of *C++ Programming Course - Beginner to Advanced*. A function that finds the biggest number in a list passes every check, and it's still wrong. A test is like a flash card: a call, and the answer you expect. Why `assert` isn't enough; a first test with GoogleTest; reading a red report; `EXPECT` and `ASSERT`; running the tests with CMake and CTest; choosing the cards (one number, all negative, the smallest `int`, empty); doubles and `EXPECT_NEAR`; writing the tests first; coverage, and what it doesn't tell you; and random tests.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Run the tests

You need GoogleTest and `g++`; the course image has both. The first example, from inside [`code/biggest/`](code/biggest/):

```
g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
./tests
```

One of the three tests is red: that's the bug from the start of the episode.

With CMake and CTest, put four files into one folder: [`biggest.hpp`](code/biggest/biggest.hpp) and [`biggest_test.cpp`](code/biggest/biggest_test.cpp) from `code/biggest/`, and [`biggest.cpp`](code/biggest_fixed/biggest.cpp) (the fixed one) and [`CMakeLists.txt`](code/biggest_fixed/CMakeLists.txt) from `code/biggest_fixed/`. Then:

```
cmake -B build -G Ninja
cmake --build build
ctest --test-dir build
```

```
$ ctest --test-dir build
Internal ctest changing into directory: /cpp13/biggest/build
Test project /cpp13/biggest/build
    Start 1: Biggest.NormalList
1/3 Test #1: Biggest.NormalList ...............   Passed    0.00 sec
    Start 2: Biggest.AllNegative
2/3 Test #2: Biggest.AllNegative ..............   Passed    0.00 sec
    Start 3: Biggest.OneNumber
3/3 Test #3: Biggest.OneNumber ................   Passed    0.00 sec

100% tests passed, 0 tests failed out of 3

Total Test time (real) =   0.02 sec
```

## Problem time

### 1 · Valid anagram, with the tests first

Two texts are anagrams if they use the same letters, the same number of times, like `listen` and `silent`. Capitals count as small letters, and anything that isn't a letter from a to z is ignored, so `Dormitory` and `dirty room` are anagrams too.

```cpp
#pragma once
#include <string_view>

// Do a and b use the same letters, the same number of times?
// Capitals count as small letters; anything that isn't a
// letter from a to z is ignored.
bool is_anagram(std::string_view a, std::string_view b);
```

Don't write the function yet. Which cards would you write?

<details>
<summary>One deck</summary>

[`code/anagram/anagram_test.cpp`](code/anagram/anagram_test.cpp):

```cpp
#include "anagram.hpp"
#include <gtest/gtest.h>
#include <string>
#include <vector>

struct Card {
    std::string a;
    std::string b;
    bool expected;
};

TEST(Anagram, WholeDeck) {
    const std::vector<Card> cards = {
        {"listen", "silent", true},
        {"hello", "world", false},
        {"Dormitory", "dirty room", true},
        {"off", "foo", false},
        {"cars", "car", false},
        {"car", "cars", false},
        {"", "", true},
    };
    for (const Card& card : cards) {
        EXPECT_EQ(is_anagram(card.a, card.b), card.expected)
            << card.a << " / " << card.b;
    }
}
```

`off` and `foo` use the same letters, but not the same number of times. `cars` and `car` have one letter too many on the left, then on the right. Two empty texts use no letters at all, so they match.

With a function that isn't written yet and always says no ([`code/anagram/1_stub/anagram.cpp`](code/anagram/1_stub/anagram.cpp)), the three cards that expect yes are red ([`code/output_anagram_1_stub.txt`](code/output_anagram_1_stub.txt)).
</details>

<details>
<summary>One solution: sort the letters</summary>

Keep only the letters, make them small, sort them, and compare. Easy to see that it's right. [`code/anagram/2_sorted/anagram.cpp`](code/anagram/2_sorted/anagram.cpp):

```cpp
#include "anagram.hpp"
#include <algorithm>
#include <cctype>
#include <string>

std::string sorted_letters(std::string_view text) {
    std::string letters;
    for (unsigned char c : text) {
        if (std::isalpha(c)) letters += std::tolower(c);
    }
    std::ranges::sort(letters);
    return letters;
}

bool is_anagram(std::string_view a, std::string_view b) {
    return sorted_letters(a) == sorted_letters(b);
}
```

```
$ g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
[==========] 1 test from 1 test suite ran. (0 ms total)
[  PASSED  ] 1 test.
```
</details>

<details>
<summary>A faster one: count them</summary>

One counter per letter: up for the first text, down for the second. The first try ([`code/anagram/3_count/anagram.cpp`](code/anagram/3_count/anagram.cpp)) is red on one card:

```
$ g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
anagram_test.cpp:23: Failure
Expected equality of these values:
  is_anagram(card.a, card.b)
    Which is: true
  card.expected
    Which is: false
cars / car

[  FAILED  ] Anagram.WholeDeck (1 ms)
[==========] 1 test from 1 test suite ran. (2 ms total)
[  PASSED  ] 0 tests.
```

An `s` is left over at the end, and nobody asked. So look at the counters once more: all of them have to be 0 ([`code/anagram/4_leftovers/anagram.cpp`](code/anagram/4_leftovers/anagram.cpp)). Now every card is green ([`code/output_anagram_4_leftovers.txt`](code/output_anagram_4_leftovers.txt)). The times of both, five runs each, are in [`code/output_speed_runs.txt`](code/output_speed_runs.txt).
</details>

### 2 · All green, and still wrong

This version passes all seven cards, and every line of it ran (100% coverage, [`code/output_coverage.txt`](code/output_coverage.txt)). It still has a bug. Can you find it?

[`code/anagram/4_leftovers/anagram.cpp`](code/anagram/4_leftovers/anagram.cpp):

```cpp
#include "anagram.hpp"
#include <array>
#include <cctype>

int slot(unsigned char c) {  // a: 0, b: 1, and so on
    int letter = std::tolower(c);
    if (letter >= 'a' && letter < 'z') return letter - 'a';
    return -1;  // not a letter
}

bool is_anagram(std::string_view a, std::string_view b) {
    std::array<int, 26> counts{};
    for (char c : a) {
        if (slot(c) >= 0) ++counts[slot(c)];
    }
    for (char c : b) {
        if (slot(c) >= 0) --counts[slot(c)];
    }
    for (int count : counts) {
        if (count != 0) return false;
    }
    return true;
}
```

<details>
<summary>The answer</summary>

`letter < 'z'` should be `letter <= 'z'`. The `z` is thrown away, as if it were a space, and no card has a `z` in it. Coverage says that every line ran, not that every line is right.

You can let the computer look for it: make random words, ask the fast version and the slow one we trust, and compare ([`code/anagram/random/random_test.cpp`](code/anagram/random/random_test.cpp)):

```
$ g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
random_test.cpp:22: Failure
Expected equality of these values:
  is_anagram(a, b)
    Which is: true
  slow_anagram(a, b)
    Which is: false
pair 446: '' 'z'

[  FAILED  ] Anagram.SameAsTheSlowOne (1 ms)
[==========] 1 test from 1 test suite ran. (3 ms total)
[  PASSED  ] 0 tests.
```

It stops at pair 446. (With another compiler's library, the same seed gives other words, and it may stop at another pair.)

First write a card for the bug, and see it red ([`code/anagram/5_fixed/anagram_test.cpp`](code/anagram/5_fixed/anagram_test.cpp), [`code/output_anagram_5_red.txt`](code/output_anagram_5_red.txt)). Then fix it ([`code/anagram/5_fixed/anagram.cpp`](code/anagram/5_fixed/anagram.cpp)):

```
$ g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
[==========] 1 test from 1 test suite ran. (0 ms total)
[  PASSED  ] 1 test.
```

And a million random pairs agree ([`code/output_random_green.txt`](code/output_random_green.txt)).
</details>

## Interview corner

**`int position(const std::vector<int>& numbers, int wanted);` gives back where `wanted` is in the list, or -1 if it isn't there. How would you test it?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

Start with a question of your own: if the number is there twice, which position do you want? Say, the first one. Then name your cards: in the middle, first, last, not there, there twice, one number, and an empty list.

You don't need a framework: a table, a loop and an `if` are enough. [`code/position_checks.cpp`](code/position_checks.cpp):

```cpp
#include <print>
#include <string>
#include <vector>

int position(const std::vector<int>& numbers, int wanted) {
    for (std::size_t i = 0; i < numbers.size(); ++i) {
        if (numbers[i] == wanted) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

struct Card {
    std::string name;
    std::vector<int> numbers;
    int wanted;
    int expected;
};

int main() {
    const std::vector<Card> cards = {
        {"in the middle", {4, 8, 15}, 8, 1},
        {"first", {4, 8, 15}, 4, 0},
        {"last", {4, 8, 15}, 15, 2},
        {"not there", {4, 8, 15}, 7, -1},
        {"there twice", {8, 4, 8}, 8, 0},
        {"one number", {8}, 8, 0},
        {"empty", {}, 8, -1},
    };
    int failed = 0;
    for (const Card& card : cards) {
        const int got = position(card.numbers, card.wanted);
        if (got != card.expected) {
            std::println("FAILED: {}", card.name);
            ++failed;
        }
    }
    std::println("{} cards, {} failed", cards.size(), failed);
}
```

```
$ ./checks
7 cards, 0 failed
```

Then the rest: if there's a slow, simple version, compare the two on random input. And turn every bug you find into a test.
</details>

## Next

CPP14 · Undefined Behavior & Sanitizers: `x + 1 > x` is false, and then true, from the same code.
