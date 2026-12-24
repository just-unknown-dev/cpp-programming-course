# CPP22 · Structs & Classes: Your Own Types · code

Everything CPP22 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

One example runs through the whole folder: a `Fraction`, for how much of a cake is left. It starts as an open struct that lets a zero in at the bottom, and ends as a class in two files, with a constructor that refuses it.

## The class style of this act (CPP22 to CPP26)

- Types are Capitalized (`Fraction`), functions and variables are `snake_case`.
- Private members end in an underscore: `top_`, `size_`.
- `public:` first, `private:` last. In `public:`, the constructors come first (later also the destructor, copies and moves), then the other functions. The data members stand together at the very end.
- `struct` for open data without a rule: no `private:`, no underscores. `class` for a type with a rule to keep.
- Constructors fill the members in the initializer list, with braces, in the order the members are declared: `: top_{top}, bottom_{bottom}`.
- The constructor checks the rule: `assert` for our own mistakes, until exceptions arrive in CPP29.
- `const` on every member function that only looks.
- The second object is called `other`. Small types are passed by value, big ones as `const T&`.
- One-line bodies may stay inside the class; longer ones go in the `.cpp` file.
- From CPP23 on: constructors with one parameter are `explicit`.

## The files

| File | What it is | Saved run |
|---|---|---|
| `cake.cpp` | An open struct. A zero goes in at line 15, the crash comes at line 19 | `output_cake.txt`; with UBSan, which names line 9: `output_cake_ubsan.txt`; clang++ `-O2`, 75% of nothing: `output_cake_clang_O2.txt`; six builds: `output_cake_builds.txt` |
| `member.cpp` | `percent` moves into the struct | `output_member.txt` |
| `which.cpp` | `this` is the address of the object before the dot | `output_which.txt` |
| `errors/looks.cpp` | No `const` on the function, so a `const` cake can't call it | `output_looks.txt` (clang++), `output_looks_gcc.txt` |
| `errors/writes.cpp` | A `const` function writes to a member | `output_writes.txt` |
| `half.cpp` | One half and two quarters aren't equal, if you only compare the members | `output_half.txt` |
| `errors/locked.cpp` | `private`: `main` can't write to `bottom_` | `output_locked.txt` |
| `entrance.cpp` | The constructor: refuse a zero, shorten, move the minus to the top | `output_entrance.txt` |
| `party.cpp`, `party_fixed.cpp` | `cake.cpp`'s main again: stopped at the mistake; and with zero over four | `output_party.txt`, `output_party_fixed.txt` |
| `kind/` | `struct`, `class`, `class` with `public:`, `struct` with `private:` (also the Short) | `output_kind_*.txt` (clang++), `output_short_*.txt` (g++); same machine code: `output_kind_same.txt` |
| `point.cpp` | A type without a rule: open is fine | `output_point.txt` |
| `setter.cpp` | A setter that checks nothing | `output_setter.txt` |
| `size.cpp` | Member functions take no room in the object | `output_size.txt` |
| `caller.cpp`, `call.cpp` | The machine code of a call, of `percent`, and of the same function with a pointer | `output_caller_asm.txt`, `output_call_asm.txt`, `output_call_asm_O2.txt` |
| `split/` | The whole type: `fraction.hpp`, `fraction.cpp`, a main, the sums, five tests | `output_split.txt`, `output_sum.txt`, `output_tests.txt` |
| `errors/semicolon.cpp` | The missing `;` after a type | `output_semicolon.txt` |
| `backdoor.cpp`, `errors/backdoor_closed.cpp` | A reference to a private member, and a copy instead | `output_backdoor.txt`, `output_backdoor_closed.txt` (clang++) |
| `older.c` | The same idea in C: the address is an ordinary first parameter | `output_older.txt` |
| `quiz/clock_open.cpp`, `quiz/clock.cpp` | Problem 2: a clock that shows 25:61, and one that can't. Both have the same `main` | `output_clock_open.txt`, `output_clock.txt` |

## Problem time

1. Write `add` for the `Fraction` in `split/fraction.hpp`. Ada eats 1/3 of a cake and Ben eats 1/6: how much is that together? Then `multiply` and `equals`. (Answers: `split/fraction.cpp`, checked in `split/fraction_test.cpp`.)
2. `quiz/clock_open.cpp` shows 23:60 and 25:61. Make both impossible without changing `main`. (An answer: `quiz/clock.cpp`.)
3. For more: a zero at the bottom isn't always our own mistake, it can come from a file or a user. Write a function `make_fraction(int top, int bottom)` that returns a `std::optional<Fraction>`, empty for a zero.
4. Harder: add 1/100000 and 1/100000. Our `add` multiplies the two bottoms, and the result doesn't fit into an `int`, which is undefined behavior. Fix it with `std::lcm`.

## Good to know

- Dividing an `int` by zero is undefined behavior. `output_cake_builds.txt` shows what it did in six builds on one machine: two crashes, another kind of stop, 0% twice, and 75%. Yours can differ.
- `assert` is gone in a Release build (`-DNDEBUG`): then `Fraction{3, 0}` gets in again, and here `Fraction{0, 0}` crashes inside the constructor, because the greatest common divisor of 0 and 0 is 0.
- The smallest `int` (`-2147483648`) can't be made positive in an `int`, so `Fraction` doesn't support it.
- `struct` and `class` differ in one more default, for inheritance: public for a `struct`, private for a `class` (CPP27). A type with a `virtual` function is bigger than its members (CPP28); ours has none.
- The addresses in `output_which.txt` change from run to run, the times in `output_tests.txt` too. There are no timings in this episode.
- In `output_caller_asm.txt`, the address goes into `rdi`, the register for the first argument on x86-64 Linux (on Windows it would be `rcx`). The target of `call` isn't filled in yet: the linker does that.

`make_cpp22_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options are for the sanitizer. `run.sh` builds every program in a scratch folder, `/cpp22`, so each command reads exactly as on screen. Programs that crash or stop run in a real terminal (a pseudo-terminal, through `script`), so the last message lands after the program's own lines.
