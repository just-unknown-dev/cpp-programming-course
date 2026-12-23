# CPP07 · Arrays, Vectors & Strings · code

Everything CPP07 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

| File | What it is | Saved run |
|---|---|---|
| `sixth.cpp` | The cold open: the sixth of five scores | `output_sixth_O0.txt` (g++ stops it), `output_sixth_O2.txt` (g++ `-O2` prints 0), `output_sixth_clang.txt` (clang++ prints 0 either way) |
| `scores.cpp` | `std::vector`: an index counts from zero; print a whole vector | `output_scores.txt` |
| `names.cpp` | `push_back`, `size`, `front`, `back`, `pop_back` | `output_names.txt` |
| `months.cpp` | `std::array`: a fixed size | `output_months.txt` |
| `errors/array_push.cpp` | A `std::array` can't grow | `output_error_array_push.txt` |
| `curve.cpp` | The range-`for` by value, by reference, and by const reference | `output_curve.txt`, `output_curve_clang.txt` (both compilers warn about the first loop) |
| `get.cpp` | Under the hood: `[]` and `.at()` in machine code | `output_get_O2.txt` |
| `past.cpp` | Reading on past the end (g++ `-O2`): the next vector's values | `output_past.txt` |
| `at.cpp` | `.at()` checks the index in every build | `output_at.txt` (g++ `-O2`), `output_at_other_builds.txt` |
| `empty.cpp` | `size() - 1` on an empty vector | `output_empty.txt` |
| `average.cpp` | A vector as a `const&` parameter | `output_average.txt` |
| `grid.cpp` | A vector of vectors | `output_grid.txt` |
| `growth.cpp`, `reserve.cpp` | Under the hood: the capacity while 1,000 items go in, and with `reserve` | `output_growth.txt`, `output_growth_clang.txt` (the same rows with libc++), `output_reserve.txt` |
| `text.cpp`, `surprises.cpp` | `std::string`: size, `[]`, `+=`, `==`; capitals come first, and `size()` counts bytes | `output_text.txt`, `output_surprises.txt` |
| `split.cpp` | `find`, `substr`, `npos` | `output_split.txt` |
| `view.cpp` | `std::string_view`: look without copying | `output_view.txt` |
| `dangling.cpp` | A view that outlives its string (clang++ warns, g++ doesn't) | `output_dangling.txt`, `output_dangling_clang.txt` |
| `older.cpp` | In older code: C arrays, C strings and the zero at the end | `output_older.txt` |
| `reverse.cpp` | Problem 1: reverse a string with two indexes | `output_reverse.txt` |
| `palindrome.cpp` | Problem 2: a palindrome, ignoring spaces, capitals and punctuation | `output_palindrome.txt` |
| `two_sum.cpp` | Problem 3: two costs that add up to a total (every pair) | `output_two_sum.txt` |
| `errors/int_index.cpp` | An `int` counter against `size()`: g++ `-Wall` warns | `output_int_index.txt` |
| `moves.cpp`, `moves_by_one.cpp` | Interview corner: how many items move while 1,000 go in: doubling, and one more each time | `output_moves.txt`, `output_moves_by_one.txt` |
| `six.cpp`, `safe.cpp` | The Short: the cold open and `.at()` | `output_short_six.txt`, `output_short_safe.txt` |

`make_cpp07_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o scores scores.cpp`, `./scores`). `palindrome` reads the keyboard, and `sixth`, `at` and `safe` crash on purpose; those run in a real terminal (a pseudo-terminal, through `script`), so the saved runs show the typed text and the shell's `Aborted` line, as your terminal does.

`sixth`, `past`, `six` and `dangling` read memory that isn't theirs. That is undefined behavior: these are the results on one machine with these compilers, and yours can differ (`dangling`'s garbage changes on every run). Nothing in this episode is timed, so there's no `run_speed.sh`.
