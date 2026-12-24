# C++ Programming Course - Beginner to Advanced · the code

The programs, practice problems and saved runs behind **C++ Programming Course - Beginner to Advanced**, a course on the Just Known YouTube channel for students and interview prep: from a first program through memory and pointers, classes, templates and the standard library, data structures, algorithms and interview patterns, to advanced C++. Modern C++23 (with C++26 features shown as previews), every program compiled and run with both GCC and Clang.

The playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

Every command and output in the videos comes from a real run of this code in one pinned Docker image: each episode's runs are saved next to its code as `output_*.txt`.

## The episodes

### Act I · First Steps

| Episode | Code |
|---|---|
| CPP01 · What Is C++? Your First Program | [`cpp01-what-is-cpp/`](cpp01-what-is-cpp/) |
| CPP02 · Variables, Types & `sizeof` | [`cpp02-variables-types-and-sizeof/`](cpp02-variables-types-and-sizeof/) |
| CPP03 · Operators, Input & Output | [`cpp03-operators-input-and-output/`](cpp03-operators-input-and-output/) |
| CPP04 · Making Decisions: `if`, `switch` & Logic | [`cpp04-making-decisions/`](cpp04-making-decisions/) |
| CPP05 · Loops | [`cpp05-loops/`](cpp05-loops/) |
| CPP06 · Functions | [`cpp06-functions/`](cpp06-functions/) |
| CPP07 · Arrays, Vectors & Strings | [`cpp07-arrays-vectors-and-strings/`](cpp07-arrays-vectors-and-strings/) |
| CPP08 · Project: The Terminal Quiz Game | [`cpp08-project-terminal-quiz-game/`](cpp08-project-terminal-quiz-game/) |

### Act II · How Programs Are Built

| Episode | Code |
|---|---|
| CPP09 · From Source to Executable: Compiling & Linking | [`cpp09-compiling-and-linking/`](cpp09-compiling-and-linking/) |
| CPP10 · Headers, Multiple Files, Namespaces & Modules | [`cpp10-headers-namespaces-and-modules/`](cpp10-headers-namespaces-and-modules/) |
| CPP11 · CMake: Building Real Projects | [`cpp11-cmake/`](cpp11-cmake/) |
| CPP12 · Debugging: Reading Errors & Using a Debugger | [`cpp12-debugging/`](cpp12-debugging/) |
| CPP13 · Testing Your Code | [`cpp13-testing/`](cpp13-testing/) |
| CPP14 · Undefined Behavior & Sanitizers | [`cpp14-undefined-behavior-and-sanitizers/`](cpp14-undefined-behavior-and-sanitizers/) |
| CPP15 · Project: Text Stats CLI | [`cpp15-project-text-stats-cli/`](cpp15-project-text-stats-cli/) |

### Act III · Memory & Pointers

| Episode | Code |
|---|---|
| CPP16 · Stack, Heap & Memory Layout | [`cpp16-stack-heap-and-memory-layout/`](cpp16-stack-heap-and-memory-layout/) |
| CPP17 · Pointers & Arrays | [`cpp17-pointers-and-arrays/`](cpp17-pointers-and-arrays/) |
| CPP18 · References & const | [`cpp18-references-and-const/`](cpp18-references-and-const/) |
| CPP19 · Dynamic Memory: new, delete & What Goes Wrong | [`cpp19-dynamic-memory/`](cpp19-dynamic-memory/) |
| CPP20 · RAII & Smart Pointers | [`cpp20-raii-and-smart-pointers/`](cpp20-raii-and-smart-pointers/) |
| CPP21 · Project: A Linked List from Scratch | [`cpp21-project-linked-list/`](cpp21-project-linked-list/) |

### Act IV · Classes & Object-Oriented C++

| Episode | Code |
|---|---|
| CPP22 · Structs & Classes: Your Own Types | [`cpp22-structs-and-classes/`](cpp22-structs-and-classes/) |
| CPP23 · Constructors, Destructors & Object Lifetime | [`cpp23-constructors-and-destructors/`](cpp23-constructors-and-destructors/) |
| CPP24 · Copying Objects & the Rule of Three | [`cpp24-copying-and-the-rule-of-three/`](cpp24-copying-and-the-rule-of-three/) |
| CPP25 · Move Semantics & the Rule of Five (and Zero) | [`cpp25-move-semantics/`](cpp25-move-semantics/) |

The course is mapped at 52 episodes in seven acts and a finale; each episode's folder is added here when the episode comes out. Each folder has a `README.md` with the episode's practice problems and interview question, and a `code/` folder with every program and its saved runs.

## Running it

Everything runs in one Docker image, so you don't need a compiler installed.

1. Install **Docker** (Docker Desktop on Windows and macOS).
2. Build the course image once, from this folder:
   ```
   docker build -t justknown/cpp-course:1 toolchain
   ```
   It's GCC 16.2.0 with libstdc++ (the official `gcc` image, pinned by digest) plus Clang 23.1 with libc++, CMake, Ninja, gdb, lldb and GoogleTest: see [`toolchain/README.md`](toolchain/README.md).
3. Open a shell in the folder with your code:
   ```
   docker run --rm -it -v "$PWD:/work" justknown/cpp-course:1
   ```
   and build as in the videos: `g++ -std=c++23 -Wall -o hello hello.cpp`, then `./hello`.

On Windows, in Git Bash put `MSYS_NO_PATHCONV=1` in front of the command and use `"$(pwd -W)"` instead of `"$PWD"`; in PowerShell use `"${PWD}:/work"`.

No Docker? [Compiler Explorer](https://godbolt.org) runs any single-file example in the browser: pick x86-64 gcc 16.2 or clang 23.1, add `-std=c++23` to the options, and tick "Execute the code" in the compiler's Output menu.

## Notes

- The saved runs are the originals, from one laptop (Intel Core i7-13700HX, Docker Desktop); each episode's `code/TOOLCHAIN.txt` lists the exact compiler versions. Executable sizes change with compiler versions, and timings change on every run and every machine.
- `make_cppNN_data.py` in each episode turned the saved runs into the video's data file. It isn't needed to run the examples and won't run outside the video project.
