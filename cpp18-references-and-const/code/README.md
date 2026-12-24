# CPP18 · References & const · code

Everything CPP18 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Four of these programs are broken on purpose:** `best.cpp`, `local.cpp`, `older.cpp` and `quiz/longer.cpp` have undefined behavior. What they print is what these compilers did on one machine. Another compiler, version, option or day can give something else. The programs in `errors/`, and two in `quiz/`, don't compile, on purpose too.

| File | What it is | Saved run |
|---|---|---|
| `best.cpp` | The cold open: the better of two scores is 55, or 0 with `-O2` | `output_best_O0.txt`, `output_best_O2.txt`; clang++ prints 55 both times: `output_best_clang.txt` |
| `best.cpp` + warnings | g++ needs `-Wall -Wextra` to warn, clang++ warns without any flags | `output_best_warn.txt`, `output_best_warn_clang.txt` |
| `best.cpp` + ASan | It stops: stack use after scope | `output_best_asan.txt` |
| `best_printf.cpp` | The same program with `printf`, for short machine code: the number it prints is a plain zero | `output_best_asm_O2.txt` |
| `best_fixed.cpp` | The fix: one `&` less, so `best` is a copy | `output_best_fixed.txt` |
| `nickname.cpp` | A reference is a second name: same variable, same address | `output_nickname.txt` |
| `not_moved.cpp`, `where.cpp` | `best = ben` copies the number; `best` still names `ada` | `output_not_moved.txt`, `output_where.txt` |
| `moved.cpp` | The same with a pointer: it moves, and `ada` keeps her points | `output_moved.txt` |
| `errors/unborn.cpp`, `errors/nothing.cpp` | A reference needs something to name, and `nullptr` won't do | `output_error_unborn.txt`, `output_error_nothing.txt` |
| `errors/readonly.cpp`, `view.cpp` | `const int&`: you can't change it through this name, but it can change | `output_error_readonly.txt`, `output_view.txt` |
| `errors/temporary.cpp`, `show.cpp` | `int&` doesn't take a plain number, `const int&` takes anything | `output_error_temporary.txt`, `output_show.txt` |
| `errors/padlocks.cpp` | Four pointers, `const` in different places, two tries each: four errors | `output_error_padlocks.txt` |
| `errors/travel.cpp` | A `const int*` can't become an `int*` | `output_error_travel.txt` |
| `local.cpp` | A reference to a local variable: g++'s program crashes, clang++'s prints a different number in every run | `output_local_gcc.txt`, `output_local_clang.txt`; g++ hands back address zero: `output_local_asm.txt` |
| `errors/local.cpp` | The same with a plain `int&`: an error since C++23 | `output_error_local.txt` |
| `local_fixed.cpp` | The fix: return the number | `output_local_fixed.txt` |
| `direct.cpp` | A temporary bound directly to a `const` reference lives as long as the reference | `output_direct.txt` |
| `best_of.cpp` | Returning a reference to something that lives longer than the call is fine | `output_best_of.txt` |
| `autos.cpp`, `loops.cpp` | `auto` makes a copy, `auto&` doesn't | `output_autos.txt`, `output_loops.txt` |
| `params.cpp` | A pointer, a `const` reference and a plain reference: the same three instructions | `output_params_asm.txt`, `output_params_asm_clang.txt` |
| `older.cpp` | In older code: `const_cast` on something that really is `const`. One variable, two values | `output_older.txt`, `output_older_builds.txt` |
| `same_type.cpp` | `const int&` and `int const&` are the same type | `output_same_type.txt` |
| `quiz/declarations.cpp`, `quiz/switch.cpp` | Problem 1: five declarations. Who can change the score, and who can move to another one? | `output_quiz_declarations.txt`, `output_quiz_switch.txt` |
| `quiz/longer.cpp`, `quiz/longer_fixed.cpp` | Problem 2: three calls that return a reference. Which one dangles? | `output_quiz_longer_gcc.txt`, `output_quiz_longer_asan.txt`, `output_quiz_longer_fixed.txt` |
| `short/reference.cpp`, `short/pointer.cpp` | The Short: pointer or reference | `output_short_reference.txt`, `output_short_pointer.txt` |

`make_cpp18_data.py` turned these saved runs into the video's data file (and checks the narrated numbers and messages against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options let the sanitizer do its work inside a container. `run.sh` builds every program in a scratch folder, `/cpp18`, so each command reads exactly as on screen. Programs that crash or print a report run in a real terminal (a pseudo-terminal, through `script`), so the messages land between the program's own lines; the report's colors are switched off in the saved text. Addresses and process numbers change from run to run, and so do the numbers clang++'s `local` prints. There are no timings in this episode.
