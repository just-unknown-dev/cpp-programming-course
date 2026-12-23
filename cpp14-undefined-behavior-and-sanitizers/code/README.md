# CPP14 · Undefined Behavior & Sanitizers · code

Everything CPP14 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Most of these programs are broken on purpose.** What they print is what these compilers did on one machine. Another compiler, version, option or day can give something else, and that's the point of the episode.

The ideas behind `grows.cpp`, `guests.cpp` and `ready.cpp` are classic ones; cppreference's page on [undefined behavior](https://en.cppreference.com/w/cpp/language/ub) shows small versions of all three.

| File | What it is | Saved run |
|---|---|---|
| `grows.cpp` | `x + 1 > x` with the biggest `int`: false with clang++, true with `-O2` | `output_grows_O0.txt`, `output_grows_O2.txt`; machine code: `output_grows_asm_O0.txt`, `output_grows_asm_O2.txt` |
| `guests.cpp` | The guest list: a loop reads a fifth number of four. With g++ `-O2`, 99 gets in | `output_guests_O0.txt`, `output_guests_O2.txt`; machine code: `output_guests_asm_O0.txt`, `output_guests_asm_O2.txt` |
| `doubling.cpp` | Doubling while `n` is above zero: 31 lines, or never ends with `-O2` (`head` cuts it off) | `output_doubling_O0.txt`, `output_doubling_O2.txt` |
| `doubling_printf.cpp` | The same loop with `printf`, for short machine code | `output_doubling_asm_O0.txt`, `output_doubling_asm_O2.txt` |
| `ready.cpp` | A `bool` nobody set: three builds, three results | `output_ready_gcc.txt`, `output_ready_clang_O0.txt`, `output_ready_clang_O2.txt`, `output_ready_asm_O2.txt` (`main` is empty) |
| `score.cpp` | An `int` nobody set, in C++23 and in C++26 (preview, g++) | `output_score.txt` |
| the four above | Four programs, four builds | `output_grid.txt` |
| `order.cpp` | Unspecified: which argument runs first | `output_order.txt`; implementation-defined, the size of a `long`: `output_long.txt` |
| the four again | What `-Wall -Wextra` catches: only `ready.cpp` | `output_warnings.txt` |
| `guests.cpp` + UBSan | It reports and carries on; with `-fno-sanitize-recover=all` it stops | `output_ubsan_guests.txt`, `output_ubsan_guests_clang.txt`, `output_ubsan_stop.txt` |
| `doubling.cpp`, `grows.cpp` + UBSan | Signed overflow (g++'s UBSan misses `grows`: the comparison is gone before the check goes in) | `output_ubsan_doubling.txt`, `output_ubsan_grows.txt`, `output_ubsan_grows_gcc.txt` |
| `guests.cpp` + ASan | It stops at the bad read | `output_asan_guests.txt`, `output_asan_guests_O2.txt` |
| `guests_fixed.cpp` | The fix: a range-`for` | `output_guests_fixed.txt` |
| `only_guests.cpp` | A run that never reaches the bug: no report | `output_only_guests.txt` |
| `ready.cpp` + sanitizers | g++'s UBSan and ASan say nothing; clang++'s MemorySanitizer does. (clang++'s UBSan checks that a `bool` holds 0 or 1, so it may report this one, depending on the leftover value) | `output_ready_san.txt`, `output_msan_ready.txt` |
| `race.cpp` | Which compiler has which sanitizer (threads are Act VII) | `output_sanitizers.txt` |
| `party/` | The guest list with two GoogleTest tests: they pass, and one fails with the sanitizers on | `output_tests.txt`, `output_tests_san.txt` |
| `speed/primes.cpp` | What the sanitizers cost | `output_speed.txt` (one session), `output_speed_runs.txt` (five runs each; taken on a busy machine, so they wobble a lot) |
| `guests_array.cpp` | A `std::array` and the library's own index check, `-D_GLIBCXX_ASSERTIONS` | `output_hardened.txt` |
| `bonus.cpp`, `bonus_fixed.cpp` | In older code: an overflow check that comes too late, and one that doesn't | `output_bonus.txt`, `output_bonus_gcc.txt`, `output_bonus_asm.txt`, `output_bonus_fixed.txt` |
| `quiz/lives.cpp` | Problem 1: fine (unsigned wraps around) | `output_quiz_lives.txt` |
| `quiz/total.cpp` | Problem 2: undefined (two `int`s are added as `int`s) | `output_quiz_total.txt` |
| `quiz/ninth.cpp` | Problem 3: fine (`.at` checks the index and stops the program) | `output_quiz_ninth.txt` |
| `quiz/room.cpp` | Problem 4: undefined (`reserve` makes room, not items). clang++'s ASan reports it with libc++; with g++ it needs `-D_GLIBCXX_SANITIZE_VECTOR`, or the library's own check | `output_quiz_room.txt`, `output_quiz_room_clang.txt` |
| `quiz/first.cpp` | Problem 5: undefined (the vector moved, the reference didn't) | `output_quiz_first.txt`, `output_quiz_first_san.txt` |
| `list.cpp`, `list_fixed.cpp` | The Short: the guest list again | `output_short_*.txt` |

`make_cpp14_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options let the sanitizers do their work inside a container. `run.sh` builds every program in a scratch folder, `/cpp14`, so each command reads exactly as on screen. Programs that print a report run in a real terminal (a pseudo-terminal, through `script`), so the report lands between the program's own lines; its colors are switched off in the saved text. Addresses and process numbers change from run to run, and so do the values nobody set (`score.cpp` in C++23, `quiz/first.cpp`). Run `doubling` yourself with `| head` when it's built with `-O2` (or press Ctrl+C): it never stops. The timings depend on the machine and on the program: another one can lose much more, or much less.
