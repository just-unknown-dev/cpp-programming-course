# CPP17 · Pointers & Arrays · code

Everything CPP17 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

One picture explains all of it: a pointer is a note with a locker number on it, and an array is a row of lockers. The locker numbers in the video (100, 104, 108 …) are made up; the addresses in these runs are real, and change every time.

| File | What it is | Saved run |
|---|---|---|
| `average.cpp` | The cold open: an array is 20 bytes in `main` and 8 in the function, which averages two scores of five. Both compilers warn | `output_average.txt`, `output_average_clang.txt` |
| `note.cpp` | A pointer and the address of the variable it points to, twice | `output_note.txt` |
| `sizes.cpp` | Every pointer here is 8 bytes; a `std::span<int>` is 16 | `output_sizes.txt` |
| `follow.cpp` | `*p = …` changes the variable, `p = …` changes the pointer | `output_follow.txt` |
| `symbols.cpp` | `int*`, `int&`, `*p`, and a star that means times, in four lines | `output_symbols.txt` |
| `pair.cpp` | `int* a, b;` makes one pointer and one `int` | `output_pair.txt` |
| `empty.cpp`, `empty_checked.cpp` | Following a `nullptr` (undefined behavior: g++ crashes, clang++ `-O2` prints a score of 0), and checking first | `output_empty.txt`, `output_empty_clang_O2.txt`, `output_empty_asan.txt`, `output_empty_checked.txt` |
| `find.cpp` | A function that returns a pointer to a player, or `nullptr`; `->` | `output_find.txt` |
| `steps.cpp` | `p + 1` is the next element: 4 bytes on for an `int`, 8 for a `double` | `output_steps.txt` |
| `brackets.cpp` | `p[3]` is `*(p + 3)`, and works on the array's name too | `output_brackets.txt` |
| `average_count.cpp` | The length as a second parameter; with 50 instead of 5 it reads past the end (undefined behavior) | `output_average_count.txt` |
| `average_span.cpp` | `std::span`: the address and the length together, for a C array, a `std::array` and a vector | `output_average_span.txt`, `output_average_span_clang.txt` |
| `walk.cpp` | Walking an array with two pointers: the first element and one past the end | `output_walk.txt` |
| `loops.cpp` | The same sum with an index, a pointer and a range-`for`: with g++ `-O2`, the same loop | `output_loops_asm.txt` |
| `wild.cpp` | A pointer nobody set (undefined behavior) | `output_wild.txt` |
| `too_far.cpp` | One step past the end (undefined behavior): the right total with g++; with clang++ `-O2`, zero in some runs and two in others (a hundred runs, counted) | `output_too_far.txt`, `output_too_far_clang_O2.txt`, `output_too_far_asan.txt` |
| `words.cpp` | In older code: a C string ends with a zero; `argv` is a pointer to pointers | `output_words.txt` |
| `interview.cpp` | What do `*p++` and `(*p)++` print? | `output_interview.txt` |
| `forgot.cpp`, `forgot_span.cpp` | The Short: the array that forgot how long it is | `output_short_forgot.txt`, `output_short_span.txt` |

## Practice problems

Try them before you open the solutions in `problems/`.

1. **Reverse an array in place.** Turn `{90, 72, 85, 64, 99}` back to front without a second array. Use two pointers. What does your code do with no numbers at all (an empty vector)? Solution: `problems/reverse.cpp` (`output_reverse.txt`). It's an exercise: in your own code, use `std::ranges::reverse`.
2. **Two sum, sorted.** The costs are sorted, smallest first. Find two that add up to a target in one pass, O(n). Solution: `problems/two_sum.cpp` (`output_two_sum.txt`). `problems/two_sum_steps.cpp` counts the looks for a thousand numbers without a match: 999, against 499,500 for every pair (`output_two_sum_steps.txt`).

Two things the programs keep simple, because `const` with pointers is the next episode: a function that only reads its numbers should take a `std::span<const int>`, and `average` needs at least one score (with none, it would divide by zero).

`make_cpp17_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options let the sanitizers do their work inside a container. `run.sh` builds every program in a scratch folder, `/cpp17`, so each command reads exactly as on screen. Addresses change from run to run, and so do the nonsense average of `average_count.cpp` and the counts for `too_far.cpp`. With undefined behavior, another compiler, version or machine can do something else. This episode has no timings.
