# CPP24 · Copying Objects & the Rule of Three · code

Everything CPP24 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

One example runs through the folder: a class `Scores` that rents its own memory, and a backup of it. It starts with a destructor and no copies, and gets them one by one.

## The class `Scores`

`scores.hpp` is the finished class: a destructor, a copy constructor and a copy assignment (the Rule of Three). `scores.cpp` has the same class with a `main`, and the earlier files are the steps on the way there.

```cpp
class Scores {
public:
    explicit Scores(int n);
    Scores(const Scores& other);             // a new object, with a block of its own
    Scores& operator=(const Scores& other);  // copy-and-swap
    ~Scores();

    int size() const;
    int get(int i) const;
    void set(int i, int value);

private:
    int size_;
    int* data_;
};
```

The class style is CPP22's: constructors, copies, destructor, then the other functions; the data last, `size_` before `data_`. CPP25 adds two functions for moving.

**Why the assignment takes `const Scores&`.** You'll often see copy-and-swap with the parameter by value: `Scores& operator=(Scores other)`, then the swaps. That works too, and saves the line with the copy. We take a reference, because then the class can also get a move assignment, `operator=(Scores&&)`, in CPP25. With the by-value version next to it, the compiler couldn't choose between the two.

## The talking type

`noisy.cpp` is CPP23's `Noisy` with three new lines between the constructor and the destructor, and every file that uses it has the very same type:

```cpp
    Noisy(const Noisy& other) : name{other.name} {
        std::println("{}: copied", name);
    }
```

CPP25 adds one for being moved. `Noisy` has no assignment that talks: `ada = ben;` works, but says nothing.

## The files

| File | What it is | Saved run |
|---|---|---|
| `player.cpp` | A copy that's right: C++ writes it, member by member | `output_player.txt` |
| `backup.cpp` | The backup that isn't one: only the pointer is copied | `output_backup.txt`; `-O2`: `output_backup_O2.txt`, `output_backup_O2_calls.txt`; four builds: `output_backup_builds.txt`; the sanitizer: `output_backup_asan.txt`; the extra warning: `output_backup_warnings.txt`, `output_backup_warnings_clang.txt` |
| `backup_deep.cpp` | With a copy constructor | `output_backup_deep.txt`, `output_backup_deep_asan.txt` |
| `errors/by_value.cpp` | A copy constructor without the `&` | `output_by_value.txt` (clang++), `output_by_value_gcc.txt` |
| `restore.cpp` | `scores = backup;` is a different function, and nobody wrote it | `output_restore.txt`, `output_restore_warnings.txt`, `output_restore_asan.txt` |
| `restore_leak.cpp` | The first try: the old block is lost | `output_restore_leak.txt`, `output_restore_leak_asan.txt` |
| `restore_self.cpp` | The second try: it fails if both sides are the same object | `output_restore_self.txt` (three runs), `output_restore_self_asan.txt` |
| `scores.cpp`, `scores.hpp` | Copy-and-swap: the finished class | `output_scores.txt`, `output_scores_asan.txt` |
| `scores_vector.cpp` | The same class with a vector inside, and none of the three functions | `output_scores_vector.txt`, `output_scores_vector_asan.txt` |
| `errors/no_copy.cpp` | A class that can't be copied, with `= delete` | `output_no_copy.txt` |
| `noisy.cpp` | A type that says when it's copied | `output_noisy.txt` |
| `greet.cpp`, `greet_ref.cpp` | Four copies nobody asked for, and none | `output_greet.txt`, `output_greet_ref.txt` |
| `speed/` | What a copy of ten million scores costs | `output_speed.txt`, all ten runs: `output_speed_runs.txt` |
| `bytes.cpp` | The copy that C++ writes, in machine code | `output_bytes_asm.txt`, `output_bytes_asm_clang.txt`; where the members are: `output_bytes_layout.txt` |
| `errors/older.cpp`, `errors/older_inside.cpp` | Before C++11: private, and never defined. The compiler stops `main`, the linker stops the class itself | `output_older.txt`, `output_older_inside.txt` |
| `quiz/` | The problems and their answers | `output_board*.txt`, `output_pushes*.txt` |
| `short/crash.cpp`, `short/fixed.cpp` | The Short | `output_short_*.txt` |

## Problem time

1. `quiz/board.cpp`: a game tries a move on a copy of its board, and the X shows up on the real one. Then it crashes. Fix it the long way, and the short way. (Answers: `quiz/board_fixed.cpp`, `quiz/board_string.cpp`.)
2. `quiz/pushes.cpp`: two `push_back`s into an empty vector. How many times does `Noisy` say `copied`? Then add `team.reserve(2);` before them. (Answers: run them.)
3. For more: write a class `Name` that keeps its letters in a block from `new char[n]`. Give it all three functions, and test it with the sanitizer: `a = b;`, `a = a;`, `a = b = c;`.
4. Harder: at the end of CPP23's exercises, `guests.cpp` counted guests, and a copy of a guest was never counted. Now you can fix it. (It needs a copy constructor that also says `++here_`. Does it need its own assignment, too?)

## Good to know

- **Deleting the same memory twice is undefined behavior**, and so is reading memory that nobody has set. `output_backup_builds.txt` shows four builds of the same file: two crash, and two (`-O2`) don't, because the compiler removed both `new` and `delete`. All four print the wrong backup. `quiz/board.cpp`, `restore.cpp` and `short/crash.cpp` do the same, on purpose.
- **The sanitizer doesn't see everything.** In `restore_self.cpp` it says nothing: the program reads a new block that nobody has written to, and AddressSanitizer doesn't check for that (CPP14). The three numbers aren't random, by the way. Here, `new` hands out the block that was given back a moment ago, and the allocator has written a note of its own into it, made from the block's address.
- **The warning for `backup.cpp` has a name**, `-Wdeprecated-copy-dtor`, and neither `-Wall` nor `-Wextra` turns it on, in g++ or in clang++. `-Wextra` does turn on `-Wdeprecated-copy`, and with it g++ finds `restore.cpp`: there is a copy constructor, but no assignment. (clang++ blames the destructor first, so it needs `-Wdeprecated-copy-dtor` there, too.) The rule behind both: if you write one of the three yourself, C++ still writes the missing copies for you, but that has been deprecated since C++11.
- **A check works, too.** `if (this == &other) return *this;` as the first line fixes `restore_self.cpp`. Copy-and-swap doesn't need it, and it has a second advantage: if there's no memory left for the copy, `new` fails before anything has changed, and the object keeps its old scores.
- **Copy-and-swap rents a new block every time**, even if the old one is big enough. `std::vector` is smarter: it reuses its block if the new values fit.
- `Scores b = a;`, `Scores b{a};` and `Scores b(a);` are the same: a new object, so the copy constructor.
- When a vector grows, it copies or moves its elements into the bigger block. `Noisy` can't be moved yet, so it's copied. How much bigger the block gets is up to the library: here, from one place to two. At the end, GCC's library destroys a vector's elements from front to back, and Clang's from back to front (`output_pushes_clang.txt`), so the last lines are in another order.
- `greet_ref.cpp` still makes no copy if you write `auto&` instead of `const auto&`. The `const` is for you: this loop only looks.
- The numbers after `and again:`, the addresses in the reports and the milliseconds change from run to run. In `speed/by_value.cpp`, one copy is 40 MB (ten million `int`s), and a call takes about 15 milliseconds.

`make_cpp24_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options are for the sanitizer. `run.sh` builds every program in a scratch folder, `/cpp24`, so each command reads exactly as on screen. It takes a few minutes; `run_speed.sh` takes about half a minute.
