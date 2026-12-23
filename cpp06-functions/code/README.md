# CPP06 · Functions · code

Everything CPP06 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

| File | What it is | Saved run |
|---|---|---|
| `swap.cpp` | The cold open: a swap that swaps nothing, and no compiler warns | `output_swap.txt`, `output_swap_clang.txt` |
| `swap_inside.cpp` | Why: inside `swap`, the copies are swapped | `output_swap_inside.txt` |
| `swap_ref.cpp` | The fix: `int&` | `output_swap_ref.txt` |
| `tip.cpp` | The parts of a function | `output_tip.txt` |
| `primes.cpp` | Episode 5's prime check as a function that returns early | `output_primes.txt` |
| `card.cpp` | `void`: a function that prints and hands nothing back | `output_card.txt` |
| `errors/scope.cpp` | A parameter only exists inside its function | `output_error_scope.txt` |
| `fits_copy.cpp`, `fits_ref.cpp` | A long text by value (copied on every call) and by `const` reference | timings: `output_fits_speed.txt` (one session), `output_fits_runs.txt` (five runs each) |
| `errors/order.cpp`, `order_fixed.cpp` | A function used before it's declared, and a declaration that fixes it | `output_error_order.txt`, `output_order_fixed.txt` |
| `tip_default.cpp` | A default argument | `output_tip_default.txt` |
| `show.cpp` | Overloading: three functions named `show` | `output_show.txt` |
| `errors/ambiguous.cpp`, `ambiguous_fixed.cpp` | A call with no best match, and the overload that was missing | `output_error_ambiguous.txt`, `output_ambiguous_fixed.txt` |
| `discount.cpp`, `discount_fixed.cpp` | A path with no `return` (undefined behavior): a crash with g++, a wrong answer with clang++ `-O2`, and the fix | `output_discount.txt`, `output_discount_clang.txt`, `output_discount_fixed.txt` |
| `call.cpp` | Under the hood: a call in machine code at `-O0`, and no call left at `-O2` | `output_call_O0.txt`, `output_call_O2.txt` |
| `factorial.cpp` | Recursion, and the debugger's view of the stack when `n` is 1 | `output_factorial.txt`, `output_factorial_gdb.txt` |
| `dive.cpp` | No base case: it crashes when the stack is full | `output_dive.txt` |
| `older.cpp` | In older code: swapping through pointers | `output_older.txt` |
| `gcd_slow.cpp`, `gcd.cpp` | Problem 1: the greatest common divisor, counting down and with Euclid's method; both count their steps | `output_gcd.txt` |
| `power_slow.cpp`, `power.cpp` | Problem 2: the last three digits of 2 to the power of 1,000,000,000; both count their multiplications | `output_power.txt` |
| `change.cpp` | Interview corner: one parameter by value, one by reference | `output_change.txt` |
| `short/swap.cpp`, `short/swap_ref.cpp`, `short/swap_std.cpp` | The Short: the bug, the fix, and `std::swap` | `output_short_swap.txt`, `output_short_ref.txt`, `output_short_std.txt` |

`make_cpp06_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` builds every program in a scratch folder, so each command reads exactly as on screen (`g++ -std=c++23 -Wall -o tip tip.cpp`, `./tip`). The two extra options are for gdb, which looks at the stack once. `discount` and `dive` crash on purpose; they run in a pseudo-terminal (through `script`), so you see what your own terminal shows. What they do is undefined behavior or depends on the stack's size, so your machine may show something else: `dive` built with `g++ -O2` never stopped here (press Ctrl+C), because the optimizer turned that last call into a loop. `gcd_slow` and `power_slow` take over a billion steps, a few seconds each. The timings in `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop, built with `-O2`), and the copying version's time moves the most, because it's mostly moving memory.
