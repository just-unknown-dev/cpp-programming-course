# CPP16 · Stack, Heap & Memory Layout · code

Everything CPP16 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, gdb 16.3; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**Your addresses will be different.** The system picks new places for the stack and the heap in every run. What stays the same is the map: from low to high, code, static memory, the heap, a huge gap, the stack.

| File | What it is | Saved run |
|---|---|---|
| `item.cpp`, `item_sorted.cpp` | One plus eight plus four: 24 bytes, or 16 with the biggest member first | `output_item.txt`, `output_item_sorted.txt`, `output_item_clang.txt` |
| `where.cpp` | Four addresses: a function, a global, a vector's first number, a local variable, two runs each | `output_where.txt` (g++), `output_where_clang.txt`, `output_where_pie.txt` (g++ with `-pie`) |
| `down.cpp` | Recursion, four calls deep: every frame is 48 bytes below the last one | `output_down.txt`; machine code: `output_down_asm.txt` |
| `forever.cpp` | The same without its `if`: how many calls fit into 8 MB | `output_forever.txt`; machine code: `output_forever_asm.txt` |
| `reuse.cpp` | Two functions, two variables, one address | `output_reuse.txt` |
| `big.cpp`, `big_fixed.cpp` | Three million `int`s as a local array (crashes), and in a vector | `output_big.txt`, `output_big_fixed.txt` |
| `scores.cpp` | A vector is 24 bytes, with three numbers or a million; gdb shows the three addresses in it | `output_scores.txt`, `output_scores_gdb.txt` |
| `strings.cpp` | 15 characters fit inside a string, 16 move to the heap (22 fit with clang++'s library) | `output_strings.txt`, `output_strings_clang.txt` |
| `ticket.cpp` | A static local variable: one for the whole program | `output_ticket.txt` |
| `align.cpp` | `alignof` for a `char`, an `int` and a `double` | `output_align.txt` |
| `shelves.cpp`, `shelves_sorted.cpp` | Where each member starts (`offsetof`), and the real bytes in gdb, eight in a row | `output_shelves.txt`, `output_shelves_gdb.txt`, `output_shelves_sorted.txt`, `output_shelves_sorted_gdb.txt` |
| `item.cpp`, `item_sorted.cpp` again | clang++'s own plan of the struct, and g++'s `-Wpadded` | `output_layout.txt`, `output_wpadded.txt` |
| `millions.cpp`, `millions_sorted.cpp` | Ten million of each: 240 MB and 160 MB (`VmRSS` is the memory the whole program uses, from Linux) | `output_millions.txt` |
| `packed.cpp` | In older code: `#pragma pack` makes it 13 bytes, and UBSan reports a misaligned address | `output_packed.txt`, `output_packed_ubsan.txt` |
| `speed/box_stack.cpp`, `speed/box_heap.cpp` | Room for sixteen `int`s, a hundred million times, on the stack and on the heap | `output_speed.txt` (one session), `output_speed_runs.txt` (five runs each, which differ a little); machine code: `output_box_stack_asm.txt`, `output_box_heap_asm.txt` |
| `quiz/sizes.cpp` | Problem 1: how big are three structs? | `output_quiz_sizes.txt`, `output_quiz_sizes_clang.txt` (clang++'s string is 24 bytes, so the third one is 32) |
| `quiz/places.cpp` | Problem 2: where do six things live? | `output_quiz_places.txt` |
| `short/item.cpp`, `short/sorted.cpp` | The Short: 24, then 16 | `output_short_item.txt`, `output_short_sorted.txt` |

`make_cpp16_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options are for gdb. `run.sh` builds every program in a scratch folder, `/cpp16`, so each command reads exactly as on screen, and programs that crash run in a real terminal (a pseudo-terminal, through `script`), so the shell's message is in the saved text.

Good to know:
- This g++ builds programs whose code and globals stay in one place, so only the heap and the stack move. clang++ here, and g++ on many systems, build programs that move as a whole (`-pie`).
- The last level of `forever.cpp` changes a little from run to run: the start of the stack moves too.
- With `-O2`, the 48-byte steps of `down.cpp` are gone: g++ puts several levels into one frame, so the addresses even go up. How frames are laid out is up to the compiler.
- With `-O2`, `big.cpp` doesn't crash: the compiler sees that only one number of the array is used, and doesn't make the array at all. That's no fix.
- The sizes are for 64-bit Linux. Other systems can use other sizes and alignments.
