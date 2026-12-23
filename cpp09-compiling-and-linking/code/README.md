# CPP09 · From Source to Executable: Compiling & Linking · code

Everything CPP09 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, GNU binutils 2.44; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

| File | What it is | Saved run |
|---|---|---|
| `main.cpp` | The cold open, and the example for the whole episode: it asks for `square(7)` and only promises that `square` exists | `output_undefined.txt` (one command), `output_compile_only.txt` (both compilers accept the file), `output_undefined_o.txt` (from `main.o`), `output_undefined_g.txt` (with `-g`: line 6) |
| `square.cpp` | The missing piece | `output_fixed.txt`, `output_link.txt` |
| `main.cpp` (again) | The tools `g++` runs | `output_driver.txt` (the whole `-###` output), `output_driver_tools.txt` (the names) |
| `main.cpp` (again) | Preprocess (`-E`): 7 lines become 1,078 | `output_preprocess.txt` |
| `macro.cpp`, `macro_fixed.cpp` | A macro replaces text: `SQUARE(2 + 3)` is 11; a function gives 25 | `output_macro.txt`, `output_macro_text.txt`, `output_macro_fixed.txt` |
| `square.cpp` (again) | Compile (`-S`): three instructions | `output_assembly.txt` |
| `main.cpp`, `square.cpp` (again) | Assemble (`-c`): the object files, and the hole in `main.o` | `output_objects.txt`, `output_main_o.txt`, `output_main_o_notes.txt` (`-r`: the notes for the linker); after the link: `output_main_linked.txt` |
| `main_println.cpp` | The same program with `println`, only to count names | `output_nm_count.txt` |
| `overloads.cpp` | Two functions, one name: `_Z6squarei` and `_Z6squared` | `output_mangling.txt`; `nm` on the object files: `output_nm.txt`, `output_nm_readable.txt`; on the start-up code and the C library: `output_nm_system.txt` |
| `utils.cpp` | A second `square`: multiple definition | `output_multiple.txt` |
| `cube.cpp` | The second piece in `libpowers`, never used | `output_static.txt`, `output_static_nm.txt`, `output_library_first.txt` (the library named before the file that needs it) |
| `square.cpp`, `cube.cpp` (again) | `libpowers.so`: the loader can't find it, then it can | `output_shared.txt`, `output_ldd.txt`, `output_shared_found.txt`, `output_rpath.txt` |
| `square_bug.cpp` | A bug in the library, fixed without building the program again | `output_swap.txt` |
| `main.cpp`, `square.cpp` (again) | Shared libraries or everything inside: sizes | `output_sizes.txt` |
| (made by `run_speed.sh`) | 21 small files: build everything, then change one | `output_build.txt` (one session), `output_build_runs.txt` (five runs each) |
| `half_main.cpp`, `half.cpp` | The trap: the return type isn't part of the name | `output_half.txt`, `output_half_o.txt`, `output_half_main_o.txt`, `output_half_lto.txt` (`-flto` does notice) |
| `errors/typo_include.cpp`, `errors/wrong_type.cpp`, `errors/no_body.cpp`, and `main.cpp` without its library | Problem 1: which step stops it? | `output_error_*.txt`, `output_deleted_library.txt`, `output_which_stage.txt` (each program taken through the steps one by one) |
| `area_main.cpp`, `area.cpp`, `area_main_fixed.cpp` | Problem 2: the function is right there | `output_area.txt`, `output_area_nm.txt`, `output_area_fixed.txt` |
| `main.cpp`, `square.cpp` (again) | The Short | `output_short_undefined.txt`, `output_short_fixed.txt` |

`make_cpp09_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

`run.sh` builds every program in a scratch folder inside the container, so each command reads exactly as on screen. Several of them are meant to fail: that's the episode. Two things change from run to run: the name of the temporary object file in `output_undefined.txt` (`/tmp/cc......o`), and the addresses `ldd` prints. `half` prints whatever was left in a register, so expect a different number with another compiler, or another set of options (clang's build prints a different one on every run). In Visual Studio the return type is part of the linker's name, so there this program shouldn't link at all. The timings in `run_speed.sh` depend on the machine (these are from Docker on an Intel Core i7-13700HX laptop, one compile after another).

Your numbers will differ on another system: the names here (`.o`, `.a`, `.so`, `nm`, `ldd`) are Linux's. On Windows with Visual Studio they are `.obj`, `.lib`, `.dll` and `dumpbin`.
