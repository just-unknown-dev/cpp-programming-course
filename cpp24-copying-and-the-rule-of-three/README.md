# CPP24 · Copying Objects & the Rule of Three

Episode 24 of *C++ Programming Course - Beginner to Advanced*. We make a backup of some scores with one equals sign. Then somebody types 40 by mistake, and the backup says 40, too. At the end, the program crashes. What C++ copies when nobody tells it how; shallow and deep copies; the copy constructor, and why it needs its `&`; the other equals sign, copy assignment; the leak and the self-assignment that a first try gets wrong; copy-and-swap; the Rule of Three, and `= delete`; a vector as a member, and none of the three; copies nobody asked for, and what they cost; the machine code of a shallow copy; and private copies in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

Some of these programs are broken on purpose. What they print is what these compilers did on one machine; another compiler, version, option or day can give something else.

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Fix the board

A game tries a move before it makes it. So it copies the board, and puts an X in the middle of the copy. Then it prints the real board, and there's the X. And at the end, the program crashes. Fix it. There's a long way, and a short one. [`code/quiz/board.cpp`](code/quiz/board.cpp):

```cpp
#include <print>
#include <string_view>

class Board {
public:
    Board() : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) cells_[i] = '.';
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
    board.print();
}
```

```
$ ./board
....X....
free(): double free detected in tcache 2
Aborted (core dumped)
```

<details>
<summary>What goes wrong</summary>

Ask the sanitizer first. The rows that matter ([`code/output_board_asan.txt`](code/output_board_asan.txt) has all of them):

```
$ g++ -std=c++23 -g -fsanitize=address -o board board.cpp
$ ./board
...
==338==ERROR: AddressSanitizer: attempting double-free on 0x77efaffe0010 in thread T0:
...
    #1 0x0000004076bd in Board::~Board() /cpp24/board.cpp:9
...
freed by thread T0 here:
...
    #1 0x0000004076bd in Board::~Board() /cpp24/board.cpp:9
...
SUMMARY: AddressSanitizer: double-free /cpp24/board.cpp:9 in Board::~Board()
...
```

A double free, in the destructor of `Board`. So a board owns something, and its copy is shallow: two boards have the same nine characters.
</details>

<details>
<summary>The long way</summary>

The Rule of Three. The copy constructor gets nine characters of its own, and copies them. The assignment is copy-and-swap, with only one member to swap. [`code/quiz/board_fixed.cpp`](code/quiz/board_fixed.cpp):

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
    board.print();
}
```

```
$ ./board
.........
```

The real board stays empty.
</details>

<details>
<summary>The short way</summary>

Nine characters are a string. So the member becomes a `std::string` with nine dots. The constructor goes, the destructor goes, and so does the crash. [`code/quiz/board_string.cpp`](code/quiz/board_string.cpp):

```cpp
#include <print>
#include <string>

class Board {
public:
    void play(int i, char who) { cells_[i] = who; }
    void print() const { std::println("{}", cells_); }

private:
    std::string cells_ = ".........";
};

int main() {
    Board board;
    Board next = board;
    next.play(4, 'X');
    board.print();
}
```

```
$ ./board
.........
```
</details>

### 2 · How many copies?

We have Ada and Ben, both `Noisy`, and an empty vector. Push back Ada, then push back Ben. How many times does `Noisy` say `copied`? [`code/quiz/pushes.cpp`](code/quiz/pushes.cpp):

```cpp
#include <print>
#include <string>
#include <vector>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    Noisy(const Noisy& other) : name{other.name} {
        std::println("{}: copied", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

int main() {
    Noisy ada{"Ada"};
    Noisy ben{"Ben"};
    std::vector<Noisy> team;
    team.push_back(ada);
    team.push_back(ben);
    std::println("main is done");
}
```

<details>
<summary>The answer</summary>

Three times.

```
$ ./pushes
Ada: hello
Ben: hello
Ada: copied
Ben: copied
Ada: copied
Ada: goodbye
main is done
Ada: goodbye
Ben: goodbye
Ben: goodbye
Ada: goodbye
```

Ada is copied into the vector: one. Now the vector is full, so for Ben, it takes a bigger block (episode 7). Ben is copied into it: two. And Ada is copied from the old block to the new one: three. That third copy is a waste, because the old Ada is thrown away right after it. The next episode avoids it.

Reserve two places first, with `team.reserve(2);`, and it's only two ([`code/quiz/pushes_reserve.cpp`](code/quiz/pushes_reserve.cpp)):

```
$ ./pushes
Ada: hello
Ben: hello
Ada: copied
Ben: copied
main is done
Ada: goodbye
Ben: goodbye
Ben: goodbye
Ada: goodbye
```

With `clang++` and its library, the count is the same, and the last goodbyes come in another order ([`code/output_pushes_clang.txt`](code/output_pushes_clang.txt)).
</details>

Two more problems, without an answer, are in [`code/README.md`](code/README.md).

## Interview corner

**What's the Rule of Three? And what goes wrong without it?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

If a class needs its own destructor, copy constructor or copy assignment, it almost always needs all three. The reason is ownership. Say the destructor deletes memory. The copy that C++ writes is shallow: it only copies the pointer. Now two objects own the same memory. A change in one shows up in the other, and at the end, it's deleted twice.

So I write a deep copy, and copy-and-swap for the assignment. Or I forbid copying.

But my first choice is none of the three: a vector or a smart pointer as a member.
</details>

## Next

CPP25 · Move Semantics & the Rule of Five (and Zero): a function called `move`, that doesn't move anything.
