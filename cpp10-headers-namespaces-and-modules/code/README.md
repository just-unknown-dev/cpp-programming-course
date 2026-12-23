# CPP10 · Headers, Multiple Files, Namespaces & Modules · code

Everything CPP10 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

A program made of several files has its own folder. A changed version of a file (one line added, or the fix) sits in a subfolder under the same name; `run.sh` puts it in place of the first one, as if you had edited it.

| Files | What it is | Saved run |
|---|---|---|
| `counter.cpp`, `with_using/counter.cpp` | The cold open: add `using namespace std;` and `count` is ambiguous (g++ with libstdc++; clang++ with libc++ accepts the same file) | `output_counter.txt`, `output_counter_using.txt`, `output_counter_clang.txt` |
| `one_file.cpp` | Two functions and `main` in one file | `output_one_file.txt` |
| `split/no_header/main.cpp` | `main` alone, without the declarations | `output_no_header.txt` |
| `split/` (`mathx.hpp`, `mathx.cpp`, `main.cpp`) | The same program in three files, built by hand; the header pasted into both (`g++ -E -P`) | `output_split.txt`, `output_pasted.txt`, `output_pasted_main.txt` |
| `split/changed/`, `split/changed_alone/` | The source file changes and the header doesn't: caught with `#include "mathx.hpp"`, silent without it | `output_changed.txt`, `output_changed_alone.txt` (not run: calling the function would be undefined behavior) |
| `twice/`, `twice/fixed/` | A header included twice, then `#pragma once`, then `#pragma once` in the other header too | `output_twice.txt`, `output_twice_fixed.txt`, `output_twice_every.txt` |
| `odr/`, `odr/fixed/` | A function defined in a header that two files include, then `inline`; `nm` shows `T`, then `W` | `output_odr.txt`, `output_odr_nm.txt`, `output_odr_fixed.txt`, `output_odr_fixed_nm.txt` |
| `floors.cpp` | Two namespaces with the same name inside | `output_floors.txt` |
| `volumes.cpp` | Nested namespaces, a using declaration, a namespace alias | `output_volumes.txt` |
| `using_header/` | `using namespace std;` in a header breaks a file that never wrote it | `output_using_header.txt` |
| `letters.cpp`, `with_using/letters.cpp` | The quiet version: 5 letters become 6, with no warning | `output_letters.txt`, `output_letters_using.txt` |
| `unnamed/`, `unnamed/fixed/` | The same helper name in two files, then an unnamed namespace around each | `output_helpers.txt`, `output_helpers_fixed.txt`, `output_helpers_nm.txt` |
| `modules/hello.cpp` | `import std;` with g++ (the std module compiled first, or with one flag) and with clang++; and without the flag, and before the module is built | `output_import_std.txt`, `output_import_oneflag.txt`, `output_import_std_clang.txt`, `output_import_noflag.txt`, `output_import_nostd.txt` |
| `modules/mathx.cppm`, `main.cpp`, `hidden.cpp` | Your own module; what isn't exported stays inside; the module has to be built first | `output_module.txt`, `output_module_hidden.txt`, `output_module_order.txt` |
| (none) | GCC 16.2's manual page on modules (its raw text) | `output_modules_manual.txt` |
| `speed/` | The same `main` with `#include <print>`, the whole library, and `import std;` | lines: `output_lines.txt`; compile times: `output_compile_speed.txt` (one session), `output_compile_runs.txt` (five runs each) |
| `older/` | In older code: an include guard, and `static` for this file only | `output_older.txt` |
| `sorting/` | Problem 1: header or source file? The pieces in their places | `output_sorting.txt` |
| `library/` | Problem 2: a small library (`gcd`, `is_prime`) and two programs that use it | `output_library.txt` |
| `interview/`, `fix_split/`, `fix_inline/` | Interview corner: `#pragma once`, and the link still fails; two fixes | `output_interview.txt`, `output_interview_split.txt`, `output_interview_inline.txt` |
| `counter.cpp`, `letters.cpp` (again) | The Short | `output_short_counter.txt`, `output_short_using.txt`, `output_short_letters.txt`, `output_short_letters_using.txt` |

`make_cpp10_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -c mathx.cpp`, `./app`). The modules need GCC 15 or newer for `import std;`, and the `bits/std.cc` step has to be done once with the same flags as your program. The compile times in `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop, one file, no optimization) and on what else it is doing: other containers were running at the time, and repeated runs moved a lot. The order never changed: in all six rounds `import std;` was the fastest, `#include <print>` took 1.5 to 1.9 times as long, and the whole library 3.0 to 3.9 times.
