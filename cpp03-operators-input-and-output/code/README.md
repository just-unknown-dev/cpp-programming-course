# CPP03 · Operators, Input & Output · code

Everything CPP03 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-18.

| File | What it is | Saved run |
|---|---|---|
| `score.cpp` | The cold open: 45 out of 50 comes out as 0% | `output_score.txt` |
| `score_fixed.cpp` | The fix: `static_cast<double>` before dividing | `output_score_fixed.txt` |
| `casts.cpp` | `static_cast`: 3.99 and -3.99 to `int`, `'A' + 1` and back to `char` | `output_casts.txt` |
| `arith.cpp` | The five arithmetic operators; `17 / 5`, `17 % 5`, `5 / 2`, `17.0 / 5` | `output_arith.txt` |
| `negative.cpp` | Division and `%` with negative numbers | `output_negative.txt` |
| `divzero.cpp` | Dividing by a number the user types: 4, then 0 | `output_divzero.txt` |
| `precedence.cpp` | Which operator goes first | `output_precedence.txt` |
| `compound.cpp` | `+=`, `*=`, `-=`, `/=`, `%=` | `output_compound.txt` |
| `incr.cpp` | `i++` gives the old value, `++j` the new one | `output_incr.txt` |
| `unsequenced.cpp` | `i++ + ++i`: undefined behavior, and both compilers warn | `output_unsequenced.txt` |
| `formats.cpp` | `std::println` format specs: precision, width, alignment, zero padding, hex, binary | `output_formats.txt` |
| `receipt.cpp` | A lined-up receipt | `output_receipt.txt` |
| `greet.cpp` | `std::cin >>`: one word at a time, and a failed read | `output_greet.txt` |
| `getline_trap.cpp`, `getline.cpp` | `std::getline` after `>>`: the leftover Enter, and the fix with `std::ws` | `output_getline_trap.txt`, `output_getline.txt` |
| `older.cpp` | In older code: `printf`, `std::cout` with `<iomanip>`, a C-style cast | `output_older.txt` |
| `hms_first.cpp`, `hms.cpp` | Problem 1: seconds to hours, minutes, seconds (the first try, then the fix) | `output_hms_first.txt`, `output_hms.txt` |
| `parity.cpp`, `parity_bug.cpp` | Problem 2: is n odd? (`% 2 == 1` fails for negatives; the `&` precedence bug) | `output_parity.txt`, `output_parity_bug.txt` |
| `incr_asm.cpp` | Interview corner: `i++` and `++i` on an `int`, in machine code | `output_incr_asm_O2.txt`, `output_incr_asm_O0.txt` |
| `score.cpp`, `score_fixed.cpp` (again) | The Short, with shorter commands | `output_short_score.txt`, `output_short_fixed.txt` |
| `speed/` | Fast I/O: reading 5,000,000 numbers, and a million lines with `std::endl` vs `'\n'` | `output_speed.txt` (one session), `output_speed_runs.txt` (five timed runs each), `output_speed_lines.txt` |

`make_cpp03_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash speed/run_speed.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o score score.cpp`, `./score`). Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`) with the input typed in after a short pause, so the saved runs show the prompt and then what was typed, as your terminal does. To try them yourself, run the program and type. `unsequenced.cpp` is undefined behavior: another compiler or version may print something else. The timings in `speed/` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop, built with `-O2` as online judges do).
