# CPP19 · Dynamic Memory: new, delete & What Goes Wrong · code

Everything CPP19 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Many of these programs are broken on purpose.** `quiz_stats.cpp` and `problems/leaks.cpp` leak. `late.cpp`, `twice.cpp`, the three `brackets` programs and `older_mixed.cpp` have undefined behavior: what they print is what these compilers did on one machine, and another compiler, version or day can give something else.

| File | What it is | Saved run |
|---|---|---|
| `quiz_stats.cpp` | The episode's example: right every time, and it leaks, because an early `return` skips the `delete[]`. (The next episode starts with this file.) | `output_quiz_stats.txt`; with `-O2` and with clang++: `output_quiz_stats_builds.txt` |
| `quiz_stats.cpp` + ASan | The leak report | `output_quiz_stats_asan.txt` |
| `quiz_stats.cpp` with about 200 MB | Two right answers, then `std::bad_alloc` | `output_quiz_stats_limit.txt` |
| `quiz_stats_byhand.cpp` | Problem 2, by hand: a `delete[]` on both ways out | `output_quiz_stats_byhand.txt` |
| `quiz_stats_vector.cpp` | Problem 2, better: a `std::vector`, no `new`, no `delete` | `output_quiz_stats_vector.txt` |
| both fixes + ASan | Nothing to report | `output_quiz_stats_fixed_asan.txt` |
| `score.cpp` | One `int`: `new`, use it, `delete` | `output_score.txt` |
| `make_score.cpp` | A value that outlives the function that made it | `output_make_score.txt` |
| `players.cpp` | A size that's known only when somebody types it: `new int[n]{}`, `delete[]` | `output_players.txt` |
| the three above + ASan | Nothing to report | `output_clean.txt` |
| `addresses.cpp` | Two small blocks are 32 bytes apart, and a block that comes back is handed out again | `output_addresses.txt` |
| `one_by_one.cpp` | Ten million `int`s in one block, and with a `new` for each | `output_one_by_one.txt` |
| `late.cpp` | Use after free: Bob gets Ada's old block, and loses his points | `output_late.txt`, `output_late_builds.txt`, `output_late_asan.txt` |
| `twice.cpp` | Double free: `nullptr` helps one pointer, not its copy | `output_twice.txt`, `output_twice_builds.txt`, `output_twice_asan.txt` |
| `brackets.cpp` | `new[]` with `delete`: looks fine with `int`s; both compilers warn | `output_brackets.txt`, `output_brackets_builds.txt`, `output_brackets_asan.txt` |
| `brackets_names.cpp` | The same with strings: it crashes | `output_brackets_names.txt` |
| `brackets_far.cpp` | The `delete` in another function: no warning without `-O2` (with it, g++ does warn), but the sanitizer sees it | `output_brackets_far.txt`, `output_brackets_far_builds.txt`, `output_brackets_far_asan.txt` |
| `older.cpp`, `older_mixed.cpp` | In older code: `malloc` and `free`, and what happens when the pairs are mixed | `output_older.txt`, `output_older_mixed_asan.txt` |
| `problems/leaks.cpp` | Problem 1: which of the three functions leak? | `output_leaks.txt`, `output_leaks_asan.txt` |
| `problems/leaks_fixed.cpp` | Its answer: every `new` has one `delete` | `output_leaks_fixed.txt` |
| `short/quiz.cpp`, `short/quiz_fixed.cpp` | The Short: the quiz again, with shorter lines | `output_short.txt`, `output_short_asan.txt`, `output_short_fixed.txt` |

**About the memory numbers.** `memory_mb()` reads `VmRSS` from `/proc/self/status`: the memory the program really uses at that moment, in units of 1,024 × 1,024 bytes. That file exists on Linux only; anywhere else (Windows, a Mac, a playground in the browser) the function returns 0, so the quiz prints `0 MB` in every row and you can't see the leak there. The numbers can move by one megabyte from run to run. With the sanitizer in it, the quiz uses more memory, even when it's fixed: the sanitizer keeps returned blocks closed for a while, to catch late uses. So look at its report there, not at the megabytes. Nothing here is a timing.

**About the leak reports.** The address sanitizer looks for leaks by itself on Linux. On a Mac, LLVM's clang does it with `ASAN_OPTIONS=detect_leaks=1`; Visual Studio's address sanitizer has no leak check. The Docker image works the same everywhere.

`make_cpp19_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options let the sanitizers do their work inside a container. `run.sh` builds every program in a scratch folder, `/cpp19`, so each command reads exactly as on screen. Programs that print a report run in a real terminal (a pseudo-terminal, through `script`), so the report lands after the program's own lines. Addresses and process numbers change from run to run.
