# CPP15 · Project: Text Stats CLI · code

The Act II project: a small command-line tool that counts the lines, words and bytes of text files, and prints the longest word and the five most common ones. A library, a program, tests, CMake, sanitizers and a release build. Everything on screen was built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, CMake 3.31.6, Ninja 1.12.1, GoogleTest 1.16.0; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

## The project

`textstats/` is the finished project. From inside it, with CMake 3.25 or newer, Ninja, GoogleTest (`libgtest-dev` on Debian and Ubuntu) and a compiler that has C++23's `<print>` (GCC 14 or newer, for example):

```
cmake --preset release
cmake --build build/release
build/release/textstats stories
```

| File | What it is |
|---|---|
| `textstats/stats.hpp`, `stats.cpp` | The library: `add` reads a text and counts it, `clean_word` takes off capitals and punctuation, `top_words` sorts |
| `textstats/main.cpp` | The program: arguments, files, folders, messages, the report |
| `textstats/tests/stats_test.cpp` | The tests (GoogleTest) |
| `textstats/CMakeLists.txt`, `CMakePresets.json` | One library, two programs; the presets `debug`, `sanitize` and `release` |
| `textstats/stories/` | Three short stories, written for this episode, and `ideas.md`, which the tool skips |

What it doesn't do: it lower-cases only the letters A to Z, so `CAFÉ` becomes `cafÉ`. Curly quotes and long dashes count as letters, because they're made of bytes that `std::ispunct` doesn't know. The longest word is the one with the most bytes, so an accented letter counts twice. A folder's own folders aren't searched. A folder that you aren't allowed to read stops the tool with an exception (episode 29) instead of a friendly message. On Windows, files are opened as text, and a line end of two bytes counts as one, so `bytes` can be smaller than the file.

## The steps

| File | What it is | Saved run |
|---|---|---|
| `first.cpp` | The cold open: a first version that counts `light.`, `light,` and `LIGHT` as different words | `output_first.txt`; the finished tool: `output_final_lighthouse.txt`, `output_final_folder.txt`, `output_final_missing.txt`; `wc`: `output_wc.txt` |
| `args.cpp` | What `main` is handed: `argc` and `argv` | `output_args.txt` |
| `read.cpp` | Read a file line by line; what happens if it isn't there | `output_read.txt`, `output_missing.txt` |
| `stages/2_before_longest/` | The project before it knows the longest word | `output_build.txt`, `output_count.txt`, `output_no_end.txt`, `output_wash_green.txt`, `output_ctest.txt`, `output_folder.txt` |
| `stages/1_first_wash/stats.cpp` | The first `clean_word`: it washes the last letter off `café` | `output_wash_red.txt` |
| `jars_walk.cpp`, `jars_map.cpp` | Count every word: a vector and a search, or a `std::map` | `output_jars.txt`, `output_speed_runs.txt` |
| `jars_looks.cpp` | The same two, counting how many labels they read for each word | `output_looks.txt` |
| `make_big.cpp` | Makes the big text from the three stories: 100,000 lines, each with one made-up name | `output_big.txt`, `output_big_stats.txt` |
| `stages/3_longest_view/stats.hpp` | **The planted bug:** the longest word as a `std::string_view` | `output_longest_build.txt`, `output_longest_warnings.txt`, `output_longest.txt`, `output_longest_bytes.txt`, `output_sanitize_tests.txt`, `output_sanitize.txt` |
| `textstats/` | The fix and its test, with the sanitizers; then the release build | `output_fixed.txt`, `output_release.txt`, `output_lines.txt` |
| `older.cpp` | The same idea in older code: `char** argv`, `fopen`, `fclose` | `output_older.txt` |
| `go.cpp`, `short_sum.cpp` | The Short: what you type after a program's name, and how to add numbers that arrive as text | `output_short_args.txt`, `output_short_quotes.txt`, `output_short_sum.txt` |

`make_cpp15_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

The planted bug is undefined behavior: what it prints depends on the compiler, the options and the machine. In the image's debug build, every run we made printed the same nonsense. In the release build, it changed from run to run.

## Act II review set

Seven small problems, one for each episode of the act. Try each one first; the solutions are in `review/`, and their runs in `output_review.txt`.

1. **The lost function** (CPP09, `1_link/`): `main.cpp` needs `minutes(int)`, and `minutes.cpp` has it. Why does the linker say `undefined reference`? Look at the object file with `nm -C`. Solution: `minutes_fixed.cpp`.
2. **Three files** (CPP10, `2_header/`): split `one_file.cpp` into `temperature.hpp`, `temperature.cpp` and `main.cpp`, with a namespace. Solution: `solution/`.
3. **Its CMakeLists.txt** (CPP11, `3_cmake/`): build your answer to number 2 with CMake: a library, a program, C++23, warnings on. Solution: `CMakeLists.txt`.
4. **The search that misses** (CPP12, `4_debug/`): `search.cpp` should print `0 1 2 3 4 5`, and it says that half of the numbers aren't there. Find out why with a debugger, not by reading. Solution: `search_fixed.cpp`.
5. **Roman numerals** (CPP13, `5_test/`): 14 is XIV. Write the tests for `roman(int)` before you write the function. Solution: `roman_test.cpp`, then `roman.cpp`.
6. **Right, and still wrong** (CPP14, `6_sanitize/`): Built with `-O2`, `runs.cpp` finds the longest run of equal numbers, and prints the right answer. It still has a bug. Let a sanitizer find it. (Without `-O2`, GCC's library may stop it first: its own checks are on in a build without optimization.) Solution: `runs_fixed.cpp`.
7. **Find** (CPP15, `7_find/`): a tool that prints every line with a word in it, with the file's name and the line number. Exit code 0 if it found something, 1 if it didn't, 2 if something went wrong. Solution: `find.cpp`.

## Reproduce

From this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` copies the project to `/textstats` inside the container and lays the stages over it one after another, so each command reads exactly as on screen. Ninja's numbered rows, the milliseconds of the tests and the addresses in the sanitizer's report change from run to run. The timings from `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop that was also busy with other work, medians of five runs).
