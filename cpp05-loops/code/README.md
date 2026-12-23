# CPP05 · Loops · code

Everything CPP05 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

| File | What it is | Saved run |
|---|---|---|
| `countdown.cpp` | The cold open: an `unsigned` countdown never stops (`head -n 8` cuts it off) | `output_countdown.txt`, `output_countdown_warn.txt` (`-Wextra`: g++ warns, clang++ doesn't) |
| `countdown_fixed.cpp` | The fix: a plain `int` | `output_countdown_fixed.txt` |
| `liftoff.cpp` | `while` | `output_liftoff.txt` |
| `liftoff_for.cpp` | The same countdown as a `for`: the same output | `output_liftoff_for.txt`, `output_liftoff_same.txt` |
| `countdown.cpp` (without `head`) | Stopping a loop that never ends with Ctrl+C | `output_ctrl_c.txt` (first and last rows; the line in square brackets says how many rows were left out) |
| `squares.cpp` | `for`: the squares of 1 to 5 | `output_squares.txt` |
| `fizzbuzz.cpp` | Episode 4's FizzBuzz, for 1 to 15 | `output_fizzbuzz.txt` |
| `errors/scope.cpp` | A `for` loop's counter can't be used after the loop | `output_error_scope.txt` |
| `pick.cpp` | `do`-`while`: ask until the answer is valid | `output_pick.txt` |
| `scores.cpp` | The range-`for`: a total and an average | `output_scores.txt` |
| `total.cpp` | `while (std::cin >> x)`: read until the input ends | `output_total.txt` |
| `jumps.cpp` | `break` and `continue` | `output_jumps.txt` |
| `table.cpp` | Nested loops: a 5 × 5 times table | `output_table.txt` |
| `offbyone.cpp` | Off by one: `<= 5` from 0 prints six stars | `output_offbyone.txt` |
| `semicolon.cpp` | A stray semicolon after `for` (both compilers warn) | `output_semicolon.txt` |
| `sum_to.cpp` | Under the hood: a summing loop in machine code, g++ `-O0` and clang++ `-O2` (no loop left) | `output_sum_to_O0.txt`, `output_sum_to_clang_O2.txt` |
| `older.cpp` | In older code: `i++` in the step; C++20's `std::views::iota` | `output_older.txt` |
| `digits.cpp`, `digits_fixed.cpp` | Problem 1: sum of the digits (and negative numbers) | `output_digits.txt`, `output_digits_fixed.txt` |
| `prime_slow.cpp`, `prime.cpp` | Problem 2: is it prime? (every divisor, then up to the square root) | `output_prime.txt`; timings: `output_prime_speed.txt` (one session), `output_prime_runs.txt` (five runs each) |
| `triangle.cpp`, `pyramid.cpp` | Problem 3: star patterns | `output_triangle.txt`, `output_pyramid.txt` |
| `count.cpp` | Interview corner: how many times does the inner line run? | `output_count.txt` |
| `countdown.cpp`, `countdown_fixed.cpp` (again) | The Short | `output_short_countdown.txt`, `output_short_fixed.txt`, `output_short_warn.txt` |

`make_cpp05_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o liftoff liftoff.cpp`, `./liftoff`). Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`) with the input typed in after a short pause, so the saved runs show the prompt and then what was typed, as your terminal does. digits, prime, triangle and pyramid print no prompt, so the number you type shows on its own line. Run `countdown` yourself with `| head` (or press Ctrl+C): it never stops. The timings in `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop, built with `-O2` as online judges do).
