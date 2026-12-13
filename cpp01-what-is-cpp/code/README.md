# CPP01 · What Is C++? Your First Program · code

Everything CPP01 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, Python 3.13.5; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-13.

| File | What it is | Saved run |
|---|---|---|
| `hello.cpp` | The first program (5 lines, 68 bytes) | `output_hello.txt` (g++), `output_hello_clang.txt` (clang++ with libc++) |
| `hello_cout.cpp` | The same program with `std::cout` ("in older code") | `output_hello_cout.txt` |
| `empty.cpp` | `int main() {}`, for the size comparison | `output_sizes.txt` |
| `print_vs_println.cpp` | Problem 1: predict the output | `output_print_vs_println.txt` |
| `name_card.cpp` | Problem 2: the framed name card | `output_name_card.txt` |
| `exit_code.cpp` | Interview corner: `return 3;` and `echo $?` | `output_exit_code.txt` |
| `errors/missing_semicolon.cpp` | First error: a missing `;` | `output_error_missing_semicolon.txt` |
| `errors/missing_include.cpp` | Second error: no `#include <print>` | `output_error_missing_include.txt` |
| `errors/misspelled_main.cpp` | Third error: `mian` instead of `main` (a linker error) | `output_error_misspelled_main.txt` |
| `speed/primes.cpp`, `speed/primes.py` | The speed race: the same prime count in C++ and Python | `output_speed.txt` |
| `hello.cpp` (again) | The Short: `wc -l` says 5 lines, the preprocessor's output 67,225 with g++ and 44,510 with Clang and libc++ | `output_short.txt` |
| `hello.cpp` (again) | The headers `#include <print>` pulls in: 235 different files, and every one in the order g++ opens it | `output_headers.txt`, `output_header_tree.txt` |

The four build stages (`-save-temps`: `hello.ii`, `hello.s`, `hello.o`, `hello`), their sizes and line counts are in `output_stages.txt`; `main`'s machine code is in `output_main_machine_code.txt`; the executable's first four bytes are in `output_elf_magic.txt`.

`make_cpp01_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash speed/run_speed.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o hello hello.cpp`, `./hello`). The dates in `ls -l` and the timings in `output_speed.txt` change on every run; `speed/run_speed.sh` is separate so re-running `run.sh` never changes the episode's timings.
