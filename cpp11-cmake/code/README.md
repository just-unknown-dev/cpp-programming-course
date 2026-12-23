# CPP11 · CMake: Building Real Projects · code

Everything CPP11 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, CMake 3.31.6, Ninja 1.12.1, GNU Make 4.4.1, Git 2.47.3, GoogleTest 1.16; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Want to try it?** Take the `toolbox/` folder: it's the finished project, and works on its own.

```
cd toolbox
cmake --preset release
cmake --build build/release
./build/release/two_sum
```

| File | What it is | Saved run |
|---|---|---|
| `toolbox/two_sum.cpp` | The cold open: checks 449,985,000 pairs of prices | `output_slow.txt` (no build type), `output_fast.txt` (`Release`); why: `output_build_type.txt`, `output_plan_flags.txt`, `output_flags.txt` (what each build type adds), `output_has_pair_slow.txt` and `output_has_pair_fast.txt` (the machine code) |
| `toolbox/two_sum.cpp` (again) | The trap: `Relase` | `output_typo.txt` |
| `toolbox/mathx/` | CPP10's library: `mathx.hpp`, `gcd.cpp`, `prime.cpp` | `output_by_hand.txt` (the five commands, no CMake) |
| `changes/bug/prime.cpp` | The library with a bug: 4, 9 and 25 are called prime | `output_by_hand.txt`, `output_stale.txt` (the bug is fixed in the file, the old library is still used), `output_by_hand_fixed.txt` |
| `steps/1_three_lines/CMakeLists.txt` | The smallest `CMakeLists.txt` | `output_configure.txt`, `output_println.txt` (`println` needs C++23) |
| `steps/2_cxx23/CMakeLists.txt` | One more line: C++23. The cold open's file too | `output_first.txt`, `output_plan.txt` (4 lines become 138), `output_disposable.txt`, `output_gitignore.txt` |
| `steps/3_library/CMakeLists.txt` | A library target; nobody says where the header is | `output_library.txt` |
| `steps/4_private/CMakeLists.txt` | Only the library itself knows (`PRIVATE`) | `output_private.txt` |
| `toolbox/CMakeLists.txt` | The finished file: `PUBLIC`, 16 lines | `output_public.txt`, `output_arrows.txt` (what reached `primes`), `output_plan_size.txt` |
| `changes/prime.cpp` | A change in the library (a shortcut for even numbers) | `output_build_all.txt` (9 steps), then `output_rebuild_none.txt` (0), `output_rebuild_prime.txt` (4), `output_rebuild_primes.txt` (2), `output_rebuild_header.txt` (7), `output_rebuild_readme.txt` (0) |
| `toolbox/CMakePresets.json` | The presets `debug` and `release` | `output_presets.txt`, `output_preset_release.txt`, `output_preset_debug.txt`, `output_preset_typo.txt` (a misspelled preset is an error) |
| `steps/5_tests/` | `find_package`: two tests with GoogleTest | `output_tests.txt` |
| `steps/6_chart/`, `bars/` | `FetchContent`: a small library from a Git repository | `output_fetch.txt` |
| `older/CMakeLists.txt` | The older style: settings for everything, `cmake ..`, `make` | `output_older.txt` |
| `problems/` | Problem 1: eleven programs from CPP04 to CPP07, one `foreach` | `output_problems.txt` (22 steps), `output_problems_run.txt` |
| `toolbox/` (again) | Problem 2: how many steps? | `output_rebuild_readme.txt`, `output_rebuild_primes.txt`, `output_rebuild_header.txt` |
| `interview/saved.cpp`, `interview/saved_fixed.cpp` | Interview corner: work inside an `assert` disappears in a `Release` build | `output_interview.txt`, `output_interview_text.txt` (what's left of the `assert`), `output_interview_fixed.txt` |
| `toolbox/two_sum.cpp` (again) | The Short | `output_short_slow.txt`, `output_short_fast.txt`, `output_short_check.txt` |
| (made by `run_speed.sh`) | Timings, five runs each: `two_sum` per build type, and the eleven programs one by one or with Ninja | `output_two_sum_runs.txt`, `output_problems_runs.txt`, `output_cores.txt` (processors in the container) |

`make_cpp11_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` copies the project to `/toolbox` inside the container and grows it there, step by step, so each command reads exactly as on screen. Some builds are meant to fail: that's the episode. It needs no network: the Git repository that `FetchContent` reads is made inside the container from `bars/`. To fetch a real library, put its web address after `GIT_REPOSITORY`.

The saved times are from 2026-12-23, with the laptop calm (about 30% load, from other programs). `run_speed.sh` times everything five times and the medians are the ones shown; in `run.sh`, the Short's two times are the middle one of five runs. Under a heavy load the same program took from 4 to 21 seconds, so if you want to compare, close everything else first.

What can differ on your machine:

- The times. These are from Docker on an Intel Core i7-13700HX laptop.
- The order of Ninja's numbered lines: it runs several steps at once. How many there are doesn't change.
- With `cmake_minimum_required(VERSION 3.28)` or higher, CMake also looks for C++20 modules in C++20 and newer code, and adds steps for that (`Scanning ...`). This project asks for 3.25, so it doesn't.
- `-Wall -Wextra`, `-g` and `-O3` are options of g++ and clang++. Visual Studio's compiler has its own (`/W4`, `/O2`), so change line 10 of `toolbox/CMakeLists.txt` there.
- If the environment variable `CMAKE_BUILD_TYPE` is set, CMake (3.22 and newer) uses it when you don't give a build type.
- With Visual Studio or Xcode, one build folder holds every build type. You choose when you build: `cmake --build build --config Release`.
