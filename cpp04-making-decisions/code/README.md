# CPP04 · Making Decisions: if, switch & Logic · code

Everything CPP04 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

| File | What it is | Saved run |
|---|---|---|
| `guess.cpp` | The cold open: `if (guess = 7)`, so every guess wins | `output_guess.txt` (no warnings), `output_guess_warn.txt` (`-Wall`, g++ and clang++) |
| `guess_fixed.cpp` | The fix: `==` | `output_guess_fixed.txt` |
| `ticket.cpp` | `if` / `else if` / `else`: ticket prices by age | `output_ticket.txt` |
| `ticket_order.cpp` | The same checks in the wrong order: an 8-year-old pays the adult price | `output_ticket_order.txt` |
| `compare.cpp` | The six comparisons, and `0.1 + 0.2 == 0.3` | `output_compare.txt` |
| `ride.cpp` | `&&`, `\|\|` and `!` | `output_ride.txt` |
| `slices.cpp`, `slices_swapped.cpp` | Short-circuiting: `people > 0 &&` guards the division; swapped, 0 people crashes | `output_slices.txt`, `output_slices_swapped.txt` |
| `leftover.cpp` | An `if` with its own variable (C++17) | `output_leftover.txt` |
| `checked.cpp` | Checking that `std::cin >>` worked | `output_checked.txt` |
| `braces.cpp`, `braces_fixed.cpp` | Without braces, an `if` guards one statement (both compilers warn), and the fix | `output_braces.txt`, `output_braces_fixed.txt` |
| `menu.cpp` | `switch`, `case`, `break`, `default` | `output_menu.txt` |
| `menu_nobreak.cpp` | A missing `break` falls through (and `-Wextra` warns) | `output_menu_nobreak.txt` |
| `vowel.cpp` | Five cases sharing one block | `output_vowel.txt` |
| `errors/switch_double.cpp` | `switch` on a `double` doesn't compile | `output_error_switch_double.txt` |
| `ternary.cpp` | The conditional operator `?:` | `output_ternary.txt` |
| `bigger.cpp` | Under the hood: an `if` in machine code, at `-O0` (a compare and a jump) and `-O2` (a conditional move) | `output_bigger_O0.txt`, `output_bigger_O2.txt` |
| `older.cpp` | In older code: an `int` as a condition, and a "Yoda condition" | `output_older.txt` |
| `errors/yoda_typo.cpp` | `if (7 = guess)` doesn't compile | `output_error_yoda_typo.txt` |
| `fizz_first.cpp`, `fizzbuzz.cpp` | Problem 1: FizzBuzz for one number (the first try, then the fix) | `output_fizz_first.txt`, `output_fizzbuzz.txt` |
| `leap_first.cpp`, `leap.cpp` | Problem 2: is it a leap year? (the first try, then the fix) | `output_leap_first.txt`, `output_leap.txt` |
| `chain.cpp` | Interview corner: `a > b > c` | `output_chain.txt` |
| `guess.cpp`, `guess_fixed.cpp` (again) | The Short | `output_short_guess.txt`, `output_short_warn.txt`, `output_short_fixed.txt` |

`make_cpp04_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o ticket ticket.cpp`, `./ticket`). Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`) with the input typed in after a short pause, so the saved runs show the prompt and then what was typed, as your terminal does. FizzBuzz and the leap-year programs print no prompt, so the number you type shows on its own line. To try them yourself, run the program and type. The two files in `errors/` don't compile, on purpose.
