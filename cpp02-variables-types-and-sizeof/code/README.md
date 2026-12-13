# CPP02 · Variables, Types & `sizeof` · code

Everything CPP02 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, gdb 16.3; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-14.

| File | What it is | Saved run |
|---|---|---|
| `variables.cpp` | Five everyday types: `int`, `double`, `char`, `bool`, `long long` | `output_variables.txt` |
| `sizes.cpp` | `sizeof` of eight types | `output_sizes.txt` (g++), `output_sizes_clang.txt` (clang++ with libc++) |
| `memory.cpp` | Three variables' addresses and sizes, run twice (the addresses move) | `output_memory.txt` |
| `peek.gdb` | gdb commands: stop at line 7 and show each variable's bytes | `output_memory_gdb.txt` |
| `limits.cpp` | `std::numeric_limits`: the ends of `int`, `long long`, `unsigned int` | `output_limits.txt` |
| `char_double.cpp` | A `char` is a small number; `0.1 + 0.2` | `output_char_double.txt` |
| `truncate.cpp` | `int a = 3.7;` compiles and gives 3 (g++ silent, clang++ warns) | `output_truncate.txt` |
| `errors/narrowing.cpp` | `int b{3.7};`: braces refuse a narrowing conversion | `output_error_narrowing.txt` |
| `errors/uninitialized.cpp` | Reading a variable that was never given a value | `output_error_uninitialized.txt` |
| `auto.cpp` | `auto` takes the type of the starting value | `output_auto.txt` |
| `constants.cpp` | `const` and `constexpr` | `output_constants.txt`, `output_constants_machine_code.txt` (objdump: 86,400 is already in the machine code) |
| `errors/const_assign.cpp` | Assigning to a `const` | `output_error_const_assign.txt` |
| `errors/constexpr_runtime.cpp` | A `constexpr` from a value only known while running | `output_error_constexpr_runtime.txt` |
| `overflow.cpp` | The biggest `int` plus one | `output_overflow.txt`, `output_ubsan.txt` (with `-fsanitize=undefined`) |
| `bits.cpp` | The bits before and after, and `unsigned` wrapping to 0 | `output_bits.txt` |
| `ub.cpp` | `x + 1 > x` at `-O0` and `-O2`: undefined behavior in action | `output_ub_clang.txt`, `output_ub.txt` |
| `wider.cpp` | The fix: a wider type | `output_wider.txt` |
| `older.cpp` | In older code: `#define`, and three ways to initialize | `output_older.txt` |
| `swap_wrong.cpp`, `swap.cpp` | Problem 1: swap two values (the wrong way, a temporary, `std::swap`) | `output_swap_wrong.txt`, `output_swap.txt` |
| `midpoint.cpp` | Problem 2: the middle of two ints, three ways | `output_midpoint.txt`, `output_midpoint_ubsan.txt` |
| `fixed_width.cpp` | Interview corner: `std::int32_t`, `std::int64_t`, `std::uint8_t` | `output_fixed_width.txt` |
| `overflow.cpp`, `ub.cpp` (again) | The Short, with shorter commands | `output_short_overflow.txt`, `output_short_ub.txt`, `output_short_ubsan.txt` |

`make_cpp02_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`). gdb needs the two extra flags:

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o sizes sizes.cpp`, `./sizes`). The addresses in `output_memory.txt` change on every run (the system randomizes where the stack starts); gdb turns that off, so `output_memory_gdb.txt`'s addresses repeat. The overflow results are undefined behavior: another compiler or version may print something else, which is the point.
