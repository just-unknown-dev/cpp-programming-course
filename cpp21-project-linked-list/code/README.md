# CPP21 · Project: A Linked List from Scratch · code

Everything CPP21 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8, GoogleTest 1.16; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

**The finished project is `linked_list/`,** and the same list with `std::unique_ptr` is `smart_list/`. If you only want one file to play with (in an online compiler, for example), take `one_file.cpp`.

**Some of the files are broken on purpose.** `million.cpp` crashes because the stack is full. `wrong_order.cpp` and `stages/1_no_clear/` lose memory. `stages/2_too_early/` uses a node after giving it back: that's undefined behavior, so another compiler, version or day can give something else. `short/walk.cpp` never ends. `errors/inside.cpp` doesn't compile.

| File | What it is | Saved run |
|---|---|---|
| `million.cpp` | A million nodes, the right sum, "done", and then a crash | `output_million.txt`; with `-O2` and with clang++: `output_million_builds.txt`; in gdb: `output_million_gdb.txt`; the size of the stack: `output_stack_limit.txt` |
| `fifty_thousand.cpp` | The same with 50,000 nodes: fine here | `output_fifty_thousand.txt` |
| `million_fixed.cpp` | A million nodes, taken apart one at a time | `output_million_fixed.txt` |
| `errors/inside.cpp` | A node can't contain a node | `output_inside.txt` |
| `three.cpp` | Step 1: three nodes, linked by hand, and the walk | `output_three.txt` |
| `node_size.cpp` | A node is 16 bytes, and two of them are 32 bytes apart (on a 32-bit machine, such as the website's playground, a node is 8 bytes) | `output_node_size.txt` |
| `linked_list/list.hpp`, `list.cpp`, `demo.cpp` | Steps 2 to 5: `push_front`, `push_back`, `size`, `find`, `remove`, `clear` | `output_demo.txt` |
| `linked_list/list_test.cpp` | Its four tests of `remove`: the first, the middle, the last, not there. The test command builds every `.cpp` file in the folder, so move `demo.cpp`, which has its own `main`, somewhere else first (`run.sh` does it in a copy) | `output_tests.txt`, `output_tests_all.txt` |
| `linked_list/classics.hpp`, `classics.cpp`, `classics_test.cpp` | The four interview problems: `reverse`, `middle`, `has_loop`, `merge`, with nine tests | the same two |
| `wrong_order.cpp` | `push_front` with its last two lines swapped: three nodes lost | `output_wrong_order.txt`, `output_wrong_order_asan.txt` |
| `stages/1_no_clear/` | The list before `clear`: all tests green, nine nodes lost | `output_remove.txt`, `output_no_clear_asan.txt` |
| `stages/2_too_early/` | `remove` with the `delete` a few lines too early | `output_too_early.txt`, `output_too_early_asan.txt` |
| `smart_list/` | Step 6: the same functions and tests with `std::unique_ptr`, without `new` and `delete` | `output_smart.txt`, `output_smart_grep.txt` |
| `floyd.cpp` | The two runners in a list that leads back to its third node, step by step | `output_floyd.txt` |
| `one_file.cpp` | The whole project in one file, with a small demo | `output_one_file.txt` |
| `speed/vector.cpp`, `speed/list.cpp` | Adding up ten million ints: a vector, a list in order, a list in random order | `output_speed.txt`, `output_speed_runs.txt`; the cache line: `output_cache_line.txt` |
| `short/walk.cpp`, `short/loop.cpp` | The Short: a list that never ends, and the two runners who notice | `output_short_walk.txt`, `output_short_loop.txt` |

**About the crash.** Every node owns the next one, so the cleanup of the first node starts the cleanup of the second one, and so on, before the first is finished. Each node takes three calls in a build without optimization, and the 8 MB stack of this machine was full after about 65,000 nodes. With `-O2`, the calls are smaller, and the same machine gets to a bit over 500,000 nodes. Neither number is a promise. The cure is `clear`: a loop that takes the list apart one node at a time. (The example on cppreference's `unique_ptr` page writes that loop in two steps: the note first goes into a local variable, and from there to `head`. With the normal deleter, the one line here does the same.)

**About the order in `push_front`.** The same mistake as in `wrong_order.cpp` behaves differently in `smart_list/`: swap the two lines there, and this machine's build crashes on the very first push, because by then, `node` has handed its node over to `head` and is empty. Try it, and read what the sanitizer says.

**About the timings.** The programs in `speed/` time only the adding up, not the building. The medians of five runs, taken in turns, are on screen. They depend on the machine (here: Docker on an Intel Core i7-13700HX laptop), and the list in random order depends on it most. `speed/list.cpp` needs about 500 MB of memory.

`make_cpp21_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
```

The two extra options let gdb and the sanitizers do their work inside a container. `run.sh` builds every program in a scratch folder, `/cpp21`, so each command reads exactly as on screen. Programs that crash or print a report run in a real terminal (a pseudo-terminal, through `script`), so the messages land after the program's own lines. Addresses and process numbers change from run to run.
