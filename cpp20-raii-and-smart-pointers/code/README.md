# CPP20 · RAII & Smart Pointers · code

Everything CPP20 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Three programs are broken on purpose.** `partners.cpp` leaks. `kept.cpp` and `owner.cpp` have undefined behavior: what they print is what these compilers did on one machine, and another compiler, version or day can give something else. The files in `errors/` don't compile, on purpose.

| File | What it is | Saved run |
|---|---|---|
| `quiz_stats_raw.cpp` | The leaking quiz from CPP19, unchanged | `output_quiz_stats_raw.txt` |
| `quiz_stats.cpp` | The same quiz with `std::make_unique`: no `delete`, no leak | `output_quiz_stats.txt`; with `-O2` and with clang++: `output_quiz_stats_builds.txt`; + ASan: `output_quiz_stats_asan.txt` |
| `cleanup.cpp` | A destructor runs on every way out of a function | `output_cleanup.txt` |
| `score_by_hand.cpp`, `score.cpp` | One `int`: with `new` and `delete` (from CPP19), and with a `unique_ptr` | `output_score_by_hand.txt`, `output_score.txt` |
| `errors/copy.cpp` | A `unique_ptr` can't be copied | `output_copy.txt`, `output_copy_clang.txt` |
| `hand_over.cpp` | `std::move` hands it over, `reset` gives the memory back early | `output_hand_over.txt` |
| `functions.cpp` | Make one, look at one, take one over: the types say who owns the player | `output_functions.txt` |
| `kept.cpp` | An address that was kept longer than its owner: a use after free | `output_kept.txt`, `output_kept_asan.txt` |
| `shared.cpp` | `shared_ptr`: the last one out turns off the light | `output_shared.txt` |
| `sizes.cpp` | 8, 8 and 16 bytes (4, 4 and 8 on a 32-bit machine, such as the website's playground) | `output_sizes.txt` |
| `allocations.cpp` | Counts the memory blocks: two with `shared_ptr` and `new`, one with `make_shared` | `output_allocations.txt` |
| `upgrade.cpp` | A `unique_ptr` can become a `shared_ptr` | `output_upgrade.txt` |
| `partners.cpp` | Two players who own each other are never cleaned up | `output_partners.txt`, `output_partners_asan.txt` |
| `partners_weak.cpp` | The same two with a `weak_ptr` | `output_partners_weak.txt` |
| `cost/best_by_hand.cpp`, `cost/best_unique.cpp` | The same function with two `delete[]` by hand and with a `unique_ptr`: its machine code | `output_cost_clang.txt`, `output_cost_gcc.txt` |
| `speed/no_copies.cpp`, `speed/copies.cpp`, `speed/two_threads.cpp` | What it costs to copy a `shared_ptr` | `output_speed.txt`, `output_speed_runs.txt` |
| `older.cpp` | In older code: `auto_ptr`, and an equals sign that empties the right-hand side | `output_older.txt`, `output_older_removed.txt` |
| `owner.cpp` | Problem 1: a tiny `unique_ptr`. Copied, it crashes | `output_owner.txt`, `output_owner_asan.txt` |
| `owner_fixed.cpp`, `errors/owner_copy.cpp` | Its answer: `= delete`, and the copy doesn't compile any more | `output_owner_fixed.txt`, `output_owner_copy.txt` |
| `problems/which.cpp` | Problem 2: the four cases, in code | `output_which.txt` |
| the good ones + ASan | Nothing to report | `output_clean.txt` |
| `short/quiz_raw.cpp`, `short/quiz.cpp` | The Short: the quiz with a raw pointer (from CPP19's Short), and with a `unique_ptr` | `output_short_raw.txt`, `output_short.txt`, `output_short_asan.txt` |

**About the memory numbers.** `memory_mb()` reads `VmRSS` from `/proc/self/status`: the memory the program really uses at that moment, in units of 1,024 × 1,024 bytes. That file exists on Linux only; anywhere else (Windows, a Mac, a playground in the browser) the function returns 0. The numbers can move by one megabyte from run to run.

**About the machine code.** With `-O2`, clang++ makes the same bytes for both versions of `best_of`. g++'s two versions differ a little, and the `unique_ptr` one is shorter. The version by hand has `{}` after `new int[n]`, because `make_unique` sets the array to zero, too; without the braces, the two wouldn't do the same work. That isn't a promise for every program: a `unique_ptr` that's passed to a function by value can cost one extra step, because the function gets the address of the smart pointer, not the smart pointer itself.

**About `owner.cpp` and `owner_fixed.cpp`.** The crash is what the build without optimization does here; with `-O2`, both compilers' builds ended without any message on this machine. `owner_fixed.cpp` is a first version, for learning: episode 23 shows how such a constructor is usually written (`explicit`, and a member initializer list). In a real program, take `std::unique_ptr`.

**About `auto_ptr`.** C++17 removed it from the standard. g++'s library still has it, with a deprecation warning, so `older.cpp` even builds there with `-std=c++23`; clang++ with libc++ refuses.

**About the timings.** Each program in `speed/` calls a small function a hundred million times. The medians of five runs, taken in turns, are on screen. They depend on the machine (here: Docker on an Intel Core i7-13700HX laptop), and on the library: g++'s counts in a cheaper way as long as the program has only one thread. Once it has started a second one, every copy has to change the counter safely, and that's the slow part. (clang's libc++ always counts the safe way.)

`make_cpp20_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options let the sanitizers do their work inside a container. `run.sh` builds every program in a scratch folder, `/cpp20`, so each command reads exactly as on screen. Programs that crash or print a report run in a real terminal (a pseudo-terminal, through `script`), so the messages land after the program's own lines. Addresses and process numbers change from run to run.
