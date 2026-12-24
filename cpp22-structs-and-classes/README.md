# CPP22 · Structs & Classes: Your Own Types

Episode 22 of *C++ Programming Course - Beginner to Advanced*, and the start of Act IV. Three quarters of a cake are left. Somebody eats the rest, and writes down zero over zero. The program carries on, and here, it dies four lines later, in a line that's fine. A struct as a type of your own; member functions, and the pointer called `this`; `const` for functions that only look; a rule that's true for every object: an invariant; `public` and `private`; a constructor that stops the zero at the entrance; `struct` or `class`; a setter that checks nothing; what a member function costs; a class in two files; a missing semicolon, and a reference that opens the lock again; and the C style in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Add two fractions

The header promises `add`. Write its body. Ada eats a third of the cake, and Ben eats a sixth: how much is that together? And who makes the answer short? Then write `multiply`, too. [`code/split/fraction.hpp`](code/split/fraction.hpp):

```cpp
#pragma once

// The bottom is always above zero, and the fraction
// is always as short as possible.
class Fraction {
public:
    Fraction(int top, int bottom);

    int percent() const { return 100 * top_ / bottom_; }
    void print() const;
    Fraction add(Fraction other) const;
    Fraction multiply(Fraction other) const;
    bool equals(Fraction other) const;

private:
    int top_;
    int bottom_;
};
```

<details>
<summary>One solution</summary>

Both fractions need the same bottom, so multiply the two: 3 × 6 = 18. The new top is 1 × 6 + 1 × 3 = 9. Nine eighteenths. `add` doesn't shorten it, because the answer goes in through the constructor, and that makes it one half. `multiply` is even simpler: top times top, bottom times bottom. [`code/split/fraction.cpp`](code/split/fraction.cpp):

```cpp
#include "fraction.hpp"
#include <cassert>
#include <numeric>
#include <print>

Fraction::Fraction(int top, int bottom)
    : top_{top}, bottom_{bottom} {
    assert(bottom != 0);
    int d = std::gcd(top, bottom);
    if (bottom < 0) d = -d;
    top_ /= d;
    bottom_ /= d;
}

void Fraction::print() const {
    std::println("{}/{}", top_, bottom_);
}

Fraction Fraction::add(Fraction other) const {
    int top = top_ * other.bottom_ + other.top_ * bottom_;
    return Fraction{top, bottom_ * other.bottom_};
}

Fraction Fraction::multiply(Fraction other) const {
    return Fraction{top_ * other.top_,
                    bottom_ * other.bottom_};
}

bool Fraction::equals(Fraction other) const {
    return top_ == other.top_ && bottom_ == other.bottom_;
}
```

[`code/split/sum.cpp`](code/split/sum.cpp) adds the two, and then takes half of three quarters:

```
$ ./sum
1/2
3/8
```

Inside `add`, we read the other fraction's private members, and that's allowed: `private` belongs to the class, not to one object. The five tests in [`code/split/fraction_test.cpp`](code/split/fraction_test.cpp) are green ([`code/output_tests.txt`](code/output_tests.txt)), and one of them checks that a zero bottom is refused. Adding with a plus sign is episode 26.
</details>

### 2 · A clock that can't be wrong

At 23:59, we press `tick`, and the clock says 23:60. Then somebody sets it to 25:61. Make both impossible, without changing `main`. Which lines would you make private, and what's missing? [`code/quiz/clock_open.cpp`](code/quiz/clock_open.cpp):

```cpp
#include <print>

struct Clock {
    int hour;
    int minute;

    void tick() { ++minute; }
    void print() const {
        std::println("{:02}:{:02}", hour, minute);
    }
};

int main() {
    Clock wall{23, 59};
    wall.tick();
    wall.print();
    wall = {25, 61};
    wall.print();
}
```

```
$ ./clock
23:60
25:61
```

<details>
<summary>One solution</summary>

Lock the hour and the minute, let the constructor refuse the 25, and after the last minute of the day, `tick` goes back to midnight.

This version goes one step further. Inside, there's only one number: the minutes since midnight. `tick` adds one, mod the minutes in a day. [`code/quiz/clock.cpp`](code/quiz/clock.cpp):

```cpp
#include <cassert>
#include <print>

class Clock {
public:
    Clock(int hour, int minute)
        : minutes_{hour * 60 + minute} {
        assert(0 <= hour && hour < 24);
        assert(0 <= minute && minute < 60);
    }
    void tick() { minutes_ = (minutes_ + 1) % (24 * 60); }
    void print() const {
        std::println("{:02}:{:02}",
                     minutes_ / 60, minutes_ % 60);
    }

private:
    int minutes_;  // since midnight
};

int main() {
    Clock wall{23, 59};
    wall.tick();
    wall.print();
    wall = {25, 61};
    wall.print();
}
```

```
$ ./clock
00:00
clock: clock.cpp:8: Clock::Clock(int, int): Assertion `0 <= hour && hour < 24' failed.
Aborted (core dumped)
```

`main` didn't change at all. So with `private`, you can rebuild the inside, and nobody outside notices. (A Release build leaves asserts out. Episode 29 has a guard that stays: exceptions.)
</details>

Two more problems, without an answer, are in [`code/README.md`](code/README.md).

## Interview corner

**What's the difference between a `struct` and a `class`? And then: why make members private?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The difference is the default. In a `struct`, members are public, and in a `class`, they're private, unless you say otherwise. Inheritance has the same default. And that's all. By habit, a `struct` is for plain data, and a `class` is for a type with a rule to keep.

Why private? Because of that rule, the invariant. If only a few functions can write to a member, the rule can only break in a few places. And I can change the inside later, without breaking the code that uses it.
</details>

## Next

CPP23 · Constructors, Destructors & Object Lifetime: three items at five each, and the total is garbage.
