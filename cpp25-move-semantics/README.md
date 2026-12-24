# CPP25 · Move Semantics & the Rule of Five (and Zero)

Episode 25 of *C++ Programming Course - Beginner to Advanced*. Two strings, and the same `std::move` on both. Afterwards, one is empty, and the other still has every word. There's no error, and no warning. A copy that carries ten million numbers, and a move that hands over one address; lvalues and rvalues; `std::move`, which is only a cast; the move constructor, and the two lines people forget; why nothing moves out of a `const` object; move assignment; `noexcept`, and why a growing vector asks for it; returning an object; the Rule of Five, and the Rule of Zero; a move in machine code; and how older code got around the copy.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · A board that won't move

This is the board from the last episode, with both copies fixed. The game copies the board, and tries an X in the middle. We like it, so we keep it: `board` equals `std::move` of `next`. The copy constructor has one new line, which tells us when nine cells are copied. [`code/quiz/board.cpp`](code/quiz/board.cpp):

```cpp
#include <print>
#include <string_view>
#include <utility>

class Board {
public:
    Board() : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) cells_[i] = '.';
    }

    Board(const Board& other) : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) {
            cells_[i] = other.cells_[i];
        }
        std::println("nine cells copied");
    }

    Board& operator=(const Board& other) {
        Board copy = other;
        std::swap(cells_, copy.cells_);
        return *this;
    }

    ~Board() { delete[] cells_; }

    void play(int i, char who) { cells_[i] = who; }
    void print() const {
        std::println("{}", std::string_view{cells_, 9});
    }

private:
    char* cells_;
};

int main() {
    Board board;
    Board next = board;
    next.play(4, 'X');
    board = std::move(next);
    board.print();
}
```

```
$ ./board
nine cells copied
nine cells copied
....X....
```

We see it twice. The first copy is fine: a try needs its own board. The second is a waste, and `std::move` doesn't help. What's missing in this class?

<details>
<summary>One solution</summary>

`Board` has its own destructor and its own copies, so C++ doesn't write any moves for it. Two functions are missing. The move constructor takes the pointer, and leaves a `nullptr`. The move assignment takes, and swaps. Both are `noexcept`. [`code/quiz/board_moves.cpp`](code/quiz/board_moves.cpp):

```cpp
#include <print>
#include <string_view>
#include <utility>

class Board {
public:
    Board() : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) cells_[i] = '.';
    }

    Board(const Board& other) : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) {
            cells_[i] = other.cells_[i];
        }
        std::println("nine cells copied");
    }

    Board& operator=(const Board& other) {
        Board copy = other;
        std::swap(cells_, copy.cells_);
        return *this;
    }

    Board(Board&& other) noexcept : cells_{other.cells_} {
        other.cells_ = nullptr;
    }

    Board& operator=(Board&& other) noexcept {
        Board taken = std::move(other);
        std::swap(cells_, taken.cells_);
        return *this;
    }

    ~Board() { delete[] cells_; }

    void play(int i, char who) { cells_[i] = who; }
    void print() const {
        std::println("{}", std::string_view{cells_, 9});
    }

private:
    char* cells_;
};

int main() {
    Board board;
    Board next = board;
    next.play(4, 'X');
    board = std::move(next);
    board.print();
}
```

```
$ ./board
nine cells copied
....X....
```

Now there's one copy, the one we want.

The short way from the last episode, the board with a string, can move already. It has none of the five functions ([`code/quiz/board_string.cpp`](code/quiz/board_string.cpp)).
</details>

### 2 · Which lines move?

We have `ada` and `ben`, both `Noisy`, and `ben` is `const`. Then come six lines, from `Noisy one` to `Noisy&& six`. Which of them say `moved`? [`code/quiz/calls.cpp`](code/quiz/calls.cpp):

```cpp
#include <print>
#include <string>
#include <utility>
#include <vector>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    Noisy(const Noisy& other) : name{other.name} {
        std::println("{}: copied", name);
    }
    Noisy(Noisy&& other) noexcept
        : name{std::move(other.name)} {
        std::println("{}: moved", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

Noisy make(const std::string& who) { return Noisy{who}; }

int main() {
    Noisy ada{"Ada"};
    const Noisy ben{"Ben"};
    std::vector<Noisy> team;

    Noisy one = ada;
    Noisy two = std::move(ada);
    Noisy three = std::move(ben);
    Noisy four = make("Cleo");
    team.push_back(make("Dan"));
    Noisy&& six = std::move(two);

    std::println("six: {}", six.name);
}
```

<details>
<summary>The answer</summary>

Only two of them: lines two and five.

| Line | What happens | Why |
|---|---|---|
| 1 | a copy | `ada` has a name |
| 2 | a move | `std::move` says: this may be taken |
| 3 | a copy | `ben` is `const`, and nobody may change him |
| 4 | nothing | Cleo is built in place |
| 5 | a move | the function's result is a temporary, and it moves into the vector |
| 6 | nothing | `six` is a second name for `two`, and nobody takes it |

```
$ ./calls
Ada: hello
Ben: hello
Ada: copied
Ada: moved
Ben: copied
Cleo: hello
Dan: hello
Dan: moved
: goodbye
six: Ada
Cleo: goodbye
Ben: goodbye
Ada: goodbye
Ada: goodbye
Dan: goodbye
Ben: goodbye
: goodbye
```

A `Noisy` that was moved from has an empty name here, so its last words are `: goodbye`.
</details>

Two more problems, without an answer, are in [`code/README.md`](code/README.md).

## Interview corner

**What does `std::move` do?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

`std::move` doesn't move anything. It's a cast to an rvalue. It says: this object may be taken.

The move constructor or the move assignment does the work. It takes the pointer, and leaves the old object valid. For the library's types, what's left inside is unspecified. If a class has no moves, or the object is `const`, you get a copy instead, without a warning.

After that, I only destroy the old object, or give it a new value. My moves are `noexcept`, so a vector uses them.

But most of my classes have none of the five. Their members can move.
</details>

## Next

CPP26 · Operator Overloading: two numbers far too big for any `int`, added with a plain plus sign.
