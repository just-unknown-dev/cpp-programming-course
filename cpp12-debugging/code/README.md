# CPP12 · Debugging: Reading Errors & Using a Debugger · code

Everything CPP12 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, gdb 16.3, lldb 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23. Most of these programs are broken on purpose.

| File | What it is | Saved run |
|---|---|---|
| `lockers.cpp` | The crash: a search with no check for the end of the list | `output_lockers.txt`, `output_lockers_gdb.txt` (`-O2 -g`: `run`, `bt`, `print`), `output_same_code.txt` (`-g` doesn't change the machine code), `output_lost_line.txt` (a crash throws buffered output away) |
| `lockers.cpp` (without `-O2`) | The same bug, stopped by g++'s own index check (on by default without optimization since g++ 15) | `output_lockers_checked.txt` (the message, then a seven-frame backtrace, `up`, `print`) |
| `lockers_fixed.cpp` | The fix: stop at the end, return -1 | `output_lockers_fixed.txt` |
| `errors/total.cpp`, `total_fixed.cpp` | One missing semicolon, three errors | `output_total.txt`, `output_total_fixed.txt` |
| `errors/players.cpp`, `players_fixed.cpp` | One wrong line, 1,373 lines of errors: `std::sort` doesn't know how to compare two players | `output_players.txt`, `output_players_wall.txt` (all of them), `output_players_clang.txt`, `output_players_fixed.txt` |
| `average.cpp`, `average_fixed.cpp` | A wrong average (the loop skips index 0), found by stepping | `output_average.txt`, `output_average_gdb.txt`, `output_average_lldb.txt`, `output_average_fixed.txt` |
| `average_print.cpp` | The same bug, found with a print to `stderr` | `output_average_print.txt` |
| `average_assert.cpp` | `assert`, and what `-DNDEBUG` does to it | `output_average_assert.txt` |
| `lives.cpp`, `lives_fixed.cpp` | A variable that changes behind your back, caught with a watchpoint | `output_lives.txt`, `output_lives_gdb.txt`, `output_lives_lldb.txt`, `output_lives_fixed.txt`, `output_lives_warn.txt` (with `-O2`, g++ does warn) |
| `average.cpp`, `peek.sh` | How a breakpoint works: the line table, the byte in the file, and the same byte in the running program (`run.sh` sets gdb's `breakpoint always-inserted` to `on`; by default, gdb puts the old byte back whenever the program stops) | `output_line_table.txt`, `output_break_file.txt`, `output_break_gdb.txt`, `output_break_memory.txt` |
| `older.cpp` | In older code: prints between `#ifdef DEBUG` and `#endif` | `output_older.txt` |
| `above.cpp`, `above_fixed.cpp` | Problem 1: zero scores above eighty (a warning finds it) | `output_above.txt`, `output_above_fixed.txt` |
| `coins.cpp`, `coins_assert.cpp`, `coins_fixed.cpp` | Problem 2: eighty-seven cents (an `assert` finds it) | `output_coins.txt`, `output_coins_assert.txt`, `output_coins_fixed.txt` |
| `steps.cpp`, `steps_fixed.cpp` | Problem 3: a loop that never ends (Ctrl+C and a breakpoint with a condition find it) | `output_steps_gdb.txt`, `output_steps_fixed.txt` |
| `short/codes.cpp`, `short/codes_fixed.cpp` | The Short | `output_short_codes.txt`, `output_short_fixed.txt` |

`make_cpp12_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`). It takes about three minutes:

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
    -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options let a debugger control another program inside Docker, and switch off the random placement of its memory. On your own computer, gdb needs neither.

To try a session yourself, open the container with a shell and type along:

```
docker run --rm -it --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
    -v "$PWD:/work" -w /work justknown/cpp-course:1 bash
echo 'add-auto-load-safe-path /usr/local' >> ~/.gdbinit
g++ -std=c++23 -O2 -g -o /tmp/lockers lockers.cpp
gdb -q /tmp/lockers
```

The `echo` line lets gdb load the helper that prints a vector as `{4071, 1180, 2206, 9513}`; without it, you see the vector's insides. On most Linux systems it isn't needed.

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen. The debugger sessions are real interactive ones: the commands are typed into a pseudo-terminal (through `script`), one after the other, and everything on the screen is saved.

`lockers`, `lives` and `codes` have undefined behavior, so what they do depends on the compiler, the options and the machine. In this image, the crash came at the same index in every run, but another computer will stop somewhere else. In `output_steps_gdb.txt`, the first value of `x` is different every time: it depends on when Ctrl+C arrives.
