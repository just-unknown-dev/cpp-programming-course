# CPP25 · Move Semantics & the Rule of Five (and Zero) · code

Everything CPP25 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

One example runs through the folder: the class `Scores` from CPP24, whose numbers go into an archive. It starts without moves, and gets them one by one.

## The class `Scores`

`scores.hpp` is the finished class: CPP24's, word for word, with two functions more. Now it has all five (the Rule of Five). `scores.cpp` has the same class with a `main`, and the `archive*.cpp` files are the steps on the way there.

```cpp
class Scores {
public:
    explicit Scores(int n);
    Scores(const Scores& other);                 // a new object, with a block of its own
    Scores& operator=(const Scores& other);      // copy-and-swap
    Scores(Scores&& other) noexcept;             // a new object, which takes the block
    Scores& operator=(Scores&& other) noexcept;  // take, swap, let go
    ~Scores();

    int size() const;
    int get(int i) const;
    void set(int i, int value);

private:
    int size_;
    int* data_;
};
```

## The talking type

`noisy.cpp` is CPP24's `Noisy` with four new lines between the copy constructor and the destructor. Every file that uses it has the very same type, except `grow_maybe.cpp`, where `noexcept` is missing on purpose:

```cpp
    Noisy(Noisy&& other) noexcept
        : name{std::move(other.name)} {
        std::println("{}: moved", name);
    }
```

A `Noisy` that was moved from has an empty name here, so its last words are `: goodbye`.

## The files

| File | What it is | Saved run |
|---|---|---|
| `two_strings.cpp` | The same `std::move` on two strings: one is empty afterwards, one isn't | `output_two_strings.txt`, `output_two_strings_clang.txt`; a checker that does say something: `output_two_strings_tidy.txt` |
| `take.cpp` | Two functions with one name: `const std::string&` looks, `std::string&&` may take | `output_take.txt` |
| `archive_label.cpp` | CPP24's class and `std::move`: it's still copied | `output_archive_label.txt` |
| `archive.cpp` | With a move constructor | `output_archive.txt`, `output_archive_asan.txt` |
| `archive_forgot.cpp` | A move constructor that doesn't blank the old pointer: a double free | `output_archive_forgot.txt`; the sanitizer: `output_archive_forgot_asan.txt`; `-O2`: `output_archive_forgot_O2.txt` |
| `scores.cpp`, `scores.hpp` | All five functions: the finished class | `output_scores.txt`, `output_scores_asan.txt` |
| `scores_vector.cpp` | The same class with a vector inside, and none of the five | `output_scores_vector.txt`, `output_scores_vector_asan.txt` |
| `same_block.cpp` | A vector's block has the same address before and after a move | `output_same_block.txt` |
| `noisy.cpp` | A type that says when it's moved | `output_noisy.txt` |
| `grow_maybe.cpp`, `grow.cpp` | A growing vector, without and with `noexcept` | `output_grow_maybe.txt`, `output_grow.txt`; with clang++: `output_grow_maybe_clang.txt`, `output_grow_clang.txt` |
| `winner.cpp`, `winner_moved.cpp` | Returning a local variable: by its name, and with `std::move` | `output_winner.txt`, `output_winner_moved.txt` |
| `team_empty.cpp`, `team.cpp` | An empty destructor turns the moves off | `output_team_empty.txt`, `output_team.txt` |
| `machine.cpp` | `std::move`, a move and a copy in machine code | `output_machine.txt`, `output_machine_clang.txt` |
| (the library) | GCC's own `unique_ptr`: the copy is deleted, the move is there | `output_unique_ptr.txt` |
| `older.cpp`, `newer.cpp` | An output parameter and a swap, and what we write today | `output_older.txt`, `output_newer.txt` |
| `speed/` | A copy and a move of ten million scores; one `push_back` into a full vector of a million | `output_speed.txt`, all twenty runs: `output_speed_runs.txt` |
| `quiz/` | The problems and their answers | `output_board*.txt`, `output_calls.txt`, `output_calls_clang.txt` |
| `short/strings.cpp` | The Short | `output_short_strings.txt` |

## Problem time

1. `quiz/board.cpp`: a game tries a move on a copy of its board, and keeps it with `board = std::move(next);`. But the nine cells are copied twice. What's missing in the class? (Answers: `quiz/board_moves.cpp`, and the short way, `quiz/board_string.cpp`.)
2. `quiz/calls.cpp`: six lines. Which of them call the move constructor? (Answer: run it.)
3. For more: take your class `Name` from CPP24's third problem, and add the two moves. Test it with the sanitizer: `a = std::move(b);`, then give `b` a new value and print both.
4. Harder: in `quiz/calls.cpp`, write `team.emplace_back("Dan");` instead of `team.push_back(make("Dan"));`. What does Dan say now? And how can you get `Noisy six = std::move(two);` to say `copied`, without touching `Noisy`?

## Good to know

- **Deleting the same memory twice is undefined behavior.** `archive_forgot.cpp` does it, on purpose. Here, it crashes in a normal build. With `-O2` it says nothing, and the wrong answer, `scores: 3 left`, is still there.
- **What's left in a string after a move** is up to the library. The standard only promises that it's still a valid string. With both libraries here, ours were empty. A `unique_ptr` is a special case: it's always null after a move.
- **Our own classes are blank after a move**, because we wrote it that way: a `Scores` has size 0. A `Board` has no cells left, and `print()` would follow a `nullptr`. So give it a new value first (`next = board;`), or let it die.
- **clang-tidy finds Ben.** It's a checker, not a compiler: `performance-move-const-arg` says that `std::move` of a `const` variable has no effect. g++ and clang++ say nothing with `-Wall -Wextra`.
- **`std::exchange`** (in `<utility>`) puts a new value in and gives you the old one, so many people write the move constructor in one line: `: size_{std::exchange(other.size_, 0)}, data_{std::exchange(other.data_, nullptr)} {}`.
- **`noexcept` is a promise.** If a function with that word does fail with an exception (episode 29), the program ends at once.
- **A growing vector** moves its elements if their move constructor is `noexcept`, or if they can't be copied at all, like a `unique_ptr`. Otherwise it copies. With `-fno-exceptions`, clang's library (libc++) always moves: `grow_maybe.cpp` says `Ada: moved` then, and it should in the playground on the Just Known website, too, which builds that way. g++'s library still copies.
- **Building in place:** for `return Noisy{who};` it's guaranteed since C++17. For a local variable with a name, like in `winner.cpp`, it's only allowed, and both compilers do it here. If they can't, `return ada;` moves by itself.
- **Which functions does C++ write for you?** Write a destructor (an empty one or `= default` counts, too) or one of the copies, and you get no moves; objects are copied instead, without a warning. Write one of the moves, and the copies are deleted. That's why it's all five, or none.
- **Short strings** (up to 15 characters in GCC's library) live inside the string itself, not on the heap. Moving one copies its characters. The strings in `two_strings.cpp` and `short/strings.cpp` are longer than that.
- `quiz/calls.cpp`, line 34: `Noisy&& six = std::move(two);` makes no new object. `six` is a reference, a second name for `two`.
- The addresses and the milliseconds change from run to run. The number of copies in `speed/million*.cpp` doesn't.

`make_cpp25_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options are for the sanitizer. `run.sh` builds every program in a scratch folder, `/cpp25`, so each command reads exactly as on screen. It takes a few minutes; `run_speed.sh` takes about half a minute.
