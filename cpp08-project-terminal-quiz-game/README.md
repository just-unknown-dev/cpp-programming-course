# CPP08 · Project: The Terminal Quiz Game

Episode 8 of *C++ Programming Course - Beginner to Advanced*, and the project of Act I. `rand` prints the same five dice in every run, and a quiz needs numbers that change. A small design on paper; a `struct` for a question; reading a whole line and checking it, so that no input can break the game; engines and seeds; why `rand() % n` isn't fair, and a distribution is; shuffling; passing an engine by reference; and a clock.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Play it

The finished game is one file, [`code/quiz.cpp`](code/quiz.cpp). From inside `code/`:

```
g++ -std=c++23 -Wall -o quiz quiz.cpp
./quiz
```

It picks five of its ten questions, mixes the answers, and keeps your score, your streak and the time. You answer with a letter. From a saved game:

```
$ ./quiz
Which function does every program need?
  a) print
  b) main
  c) start
Your answer: b
Right!
...
Score: 4 of 5
Best streak: 3
Time: 14.0 s
```

What each part of it does:

| Part | What it does |
|---|---|
| `Question` | a `struct`: the text and its options |
| `load_questions` | the ten questions, the right answer first; to add a question, add a line here |
| `read_choice` | reads a line until it's one valid letter; gives back -1 if the input has ended |
| `ask` | shuffles the options, prints one question, and says if the answer was right |
| `play` | shuffles the questions, asks five, and counts the score and the streak |
| `main` | takes a seed from `std::random_device`, and starts the game |

It was built in steps, and every step is a program of its own:

| File | What it does |
|---|---|
| [`code/step1.cpp`](code/step1.cpp) | prints one question with its letters |
| [`code/pick.cpp`](code/pick.cpp) | episode 5's menu, which never stops when a letter is typed |
| [`code/step2.cpp`](code/step2.cpp) | the fix: `read_choice` |
| [`code/dice_seed.cpp`](code/dice_seed.cpp), [`code/dice.cpp`](code/dice.cpp) | five dice from an engine: with a fixed seed, and with one from `std::random_device` |
| [`code/modulo.cpp`](code/modulo.cpp), [`code/fair.cpp`](code/fair.cpp) | `rand() % n` favors small numbers when `n` is big; a distribution doesn't |
| [`code/engine.cpp`](code/engine.cpp) | the same seed gives other dice with another compiler's library |
| [`code/step4.cpp`](code/step4.cpp) | `ask`, with shuffled options |
| [`code/step5.cpp`](code/step5.cpp) | `play`: five questions, a score and a streak |
| [`code/quiz.cpp`](code/quiz.cpp) | the finished game: a clock, and a new seed every time |

**What to try next:** accept a capital `B` as well as a small one. Add a joker that removes one wrong option. Offer another game at the end.

## Problem time

### The bug in the game

One character is missing in [`code/step5_copy.cpp`](code/step5_copy.cpp). `g++` and `clang++` don't warn, and the game runs, but now the right answer is always b:

```
$ diff step5.cpp step5_copy.cpp
53c53
< bool ask(const Question& q, std::mt19937& rng) {
---
> bool ask(const Question& q, std::mt19937 rng) {
```

Why does one missing `&` do that? Decide before you look.

<details>
<summary>The answer</summary>

Without the `&`, the parameter is a copy: `ask` gets its own copy of the engine, mixes the options with it, and throws the copy away. The engine in `play` never moves on, so every question is mixed in the same way. With another seed it may be another letter, but it's the same one all game. [`code/positions.cpp`](code/positions.cpp) prints how far the engine has moved:

```
$ ./positions
copied:       5 5 5 5 5 5
by reference: 5 6 7 8 9 10
```

So always pass an engine by reference.
</details>

### Act I review 1 · Temperature

Read a temperature in Celsius and print it in Fahrenheit, with one decimal: 21.5 gives 70.7. What should happen if the input isn't a number?

<details>
<summary>One solution</summary>

[`code/review/1_temperature.cpp`](code/review/1_temperature.cpp):

```cpp
#include <iostream>
#include <print>

int main() {
    std::print("Celsius? ");
    double celsius = 0;
    if (!(std::cin >> celsius)) {
        std::println("That's not a number.");
        return 1;
    }
    std::println("{:.1f} F", celsius * 9 / 5 + 32);
}
```

```
$ ./1_temperature
Celsius? 21.5
70.7 F
$ ./1_temperature
Celsius? -40
-40.0 F
```
</details>

### Act I review 2 · Coins

Split an amount into as few coins as possible: 100, 50, 20, 10, 5, 2 and 1. Try 287.

<details>
<summary>One solution</summary>

Take as many of the biggest coin as you can, then go on with what's left. [`code/review/2_coins.cpp`](code/review/2_coins.cpp):

```cpp
#include <iostream>
#include <print>

int main() {
    std::print("Amount? ");
    int amount = 0;
    if (!(std::cin >> amount) || amount < 0) {
        std::println("Type a whole number, 0 or more.");
        return 1;
    }
    for (int coin : {100, 50, 20, 10, 5, 2, 1}) {
        const int n = amount / coin;
        amount %= coin;
        if (n > 0) {
            std::println("{} x {}", n, coin);
        }
    }
}
```

```
$ ./2_coins
Amount? 287
2 x 100
1 x 50
1 x 20
1 x 10
1 x 5
1 x 2
```
</details>

### Act I review 3 · Grade

Read a score from 0 to 100, and print A (90 or more), B (75), C (50) or `Try again`. Turn away anything else.

<details>
<summary>One solution</summary>

[`code/review/3_grade.cpp`](code/review/3_grade.cpp):

```cpp
#include <iostream>
#include <print>

int main() {
    std::print("Score? ");
    int score = 0;
    if (!(std::cin >> score) || score < 0 || score > 100) {
        std::println("A score is a number from 0 to 100.");
        return 1;
    }
    if (score >= 90) {
        std::println("A");
    } else if (score >= 75) {
        std::println("B");
    } else if (score >= 50) {
        std::println("C");
    } else {
        std::println("Try again");
    }
}
```

```
$ ./3_grade
Score? 80
B
$ ./3_grade
Score? twenty
A score is a number from 0 to 100.
```
</details>

### Act I review 4 · Collatz

Start with a number. If it's even, halve it; if it's odd, multiply it by 3 and add 1. How many steps does it take to reach 1? Try 27.

<details>
<summary>One solution</summary>

[`code/review/4_collatz.cpp`](code/review/4_collatz.cpp):

```cpp
#include <iostream>
#include <print>

// Even: halve it. Odd: times 3 plus 1. How many steps to 1?
int main() {
    std::print("Start? ");
    long long n = 0;
    if (!(std::cin >> n) || n < 1) {
        std::println("Type a whole number, 1 or more.");
        return 1;
    }
    int steps = 0;
    while (n != 1) {
        n = n % 2 == 0 ? n / 2 : 3 * n + 1;
        ++steps;
    }
    std::println("{} steps", steps);
}
```

```
$ ./4_collatz
Start? 27
111 steps
```
</details>

### Act I review 5 · Days in a month

Write `days_in_month(year, month)`, leap years included. February 1900 has 28 days, February 2024 has 29.

<details>
<summary>One solution</summary>

[`code/review/5_days.cpp`](code/review/5_days.cpp):

```cpp
#include <print>

bool is_leap(int year) {
    return (year % 4 == 0 && year % 100 != 0) ||
           year % 400 == 0;
}

// The days in a month, 1 to 12. 0: there's no such month.
int days_in_month(int year, int month) {
    switch (month) {
        case 2:
            return is_leap(year) ? 29 : 28;
        case 4: case 6: case 9: case 11:
            return 30;
        default:
            return month >= 1 && month <= 12 ? 31 : 0;
    }
}

int main() {
    std::println("Feb 2024: {}", days_in_month(2024, 2));
    std::println("Feb 1900: {}", days_in_month(1900, 2));
    std::println("Nov 2026: {}", days_in_month(2026, 11));
    std::println("Month 13: {}", days_in_month(2026, 13));
}
```

```
$ ./5_days
Feb 2024: 29
Feb 1900: 28
Nov 2026: 30
Month 13: 0
```
</details>

### Act I review 6 · Second biggest

Find the second-biggest value in a list, in one pass. For 72, 85, 90 and 90, it's 85.

<details>
<summary>One solution</summary>

[`code/review/6_second.cpp`](code/review/6_second.cpp):

```cpp
#include <print>
#include <vector>

// The second-biggest value, or the biggest if every value is
// the same. The list must not be empty.
int second_biggest(const std::vector<int>& values) {
    int biggest = values[0];
    int second = values[0];
    for (int v : values) {
        if (v > biggest) {
            second = biggest;
            biggest = v;
        } else if (v < biggest &&
                   (v > second || second == biggest)) {
            second = v;
        }
    }
    return second;
}

int main() {
    std::println("{}", second_biggest({72, 85, 90, 90}));
    std::println("{}", second_biggest({90, 72}));
    std::println("{}", second_biggest({-3, -7, -1}));
    std::println("{}", second_biggest({5, 5, 5}));
}
```

```
$ ./6_second
85
72
-3
5
```
</details>

### Act I review 7 · Guess the number

The computer picks a number from 1 to 100, and answers `Higher` or `Lower`. Then work out why you never need more than 7 tries.

<details>
<summary>One solution</summary>

[`code/review/7_guess.cpp`](code/review/7_guess.cpp):

```cpp
#include <iostream>
#include <print>
#include <random>

int main() {
    std::random_device device;
    std::mt19937 rng{device()};
    std::uniform_int_distribution number{1, 100};
    const int secret = number(rng);
    int guess = 0;
    int tries = 0;
    while (guess != secret) {
        std::print("Your guess (1-100): ");
        if (!(std::cin >> guess)) {
            std::println("\nIt was {}.", secret);
            return 1;
        }
        ++tries;
        if (guess < secret) {
            std::println("Higher");
        } else if (guess > secret) {
            std::println("Lower");
        }
    }
    std::println("Got it in {} tries!", tries);
}
```

One game (the number is different every time):

```
$ ./7_guess
Your guess (1-100): 50
Higher
Your guess (1-100): 75
Higher
Your guess (1-100): 88
Lower
Your guess (1-100): 81
Lower
Your guess (1-100): 78
Higher
Your guess (1-100): 79
Got it in 6 tries!
```

Guess the middle every time, and each answer leaves at most half of the numbers: 100, 50, 25, 12, 6, 3, 1. So at the seventh guess, only one number is left.
</details>

## Interview corner

**You have to shuffle a deck of cards. The idea: go through the deck, and swap every card with a random card from the whole deck. Is that shuffle fair?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

No. Take three cards: they can be in six orders. Three swaps with three choices each make 3 × 3 × 3 = 27 equally likely paths, and you can't split 27 evenly into six, so some orders come up more often. For any deck of more than two cards, it never splits evenly.

The fair way is called Fisher-Yates. Start at the last card, and swap it with a random pick: itself, or any card before it. Then do the same one card earlier. That's 3 × 2 = 6 paths, one for each order, in linear time. In real code, call `std::shuffle`.

600,000 shuffles of three cards, both ways ([`code/shuffles.cpp`](code/shuffles.cpp)); a fair shuffle gives each order about 100,000 times:

```
$ ./shuffles
order   naive  Fisher-Yates
ABC     88514        100272
ACB    111094        100066
BAC    111236        100187
BCA    111114         99920
CAB     88793         99773
CBA     89249         99782
```
</details>

## Next

CPP09 · From Source to Executable: Compiling & Linking: the compiler says your code is fine, and then the build fails anyway.
