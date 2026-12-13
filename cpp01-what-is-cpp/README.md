# CPP01 · What Is C++? Your First Program

Episode 1 of *C++ Programming Course - Beginner to Advanced*. What a program is, compiled vs interpreted (a speed race against Python), where C++ runs and where it came from. Then your first program, `hello.cpp`: written, compiled with g++ and Clang, run, and opened up, through the four build steps and the executable down to `main`'s machine code. Plus `std::cout` in older code and your first three errors.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Predict the output

```cpp
#include <print>

int main() {
    std::print("Hello, ");
    std::print("world");
    std::println("!");
    std::println("Bye.");
}
```

What does it print? Decide before you run it.

<details>
<summary>The run</summary>

```
$ ./print_vs_println
Hello, world!
Bye.
```

`std::print` writes its text and stays on the same line; `std::println` writes its text and then ends the line. So the first three calls join up into `Hello, world!`, and `Bye.` lands on the line below.
</details>

### 2 · A framed name card

Print a name card with a frame around it, using only `std::println`. Make it yours, and keep the right edge straight: for now, that means counting the spaces by hand. In episode 3, the frame fits any name automatically.

<details>
<summary>One solution</summary>

[`code/name_card.cpp`](code/name_card.cpp), one `std::println` per line:

```cpp
#include <print>

int main() {
    std::println("+----------------------+");
    std::println("|  Ana                 |");
    std::println("|  C++ student         |");
    std::println("|  Episode 1 of 52     |");
    std::println("+----------------------+");
}
```

```
$ ./name_card
+----------------------+
|  Ana                 |
|  C++ student         |
|  Episode 1 of 52     |
+----------------------+
```
</details>

## Interview corner

**What does `main` return, and why can you leave out `return 0`?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

`main` returns an `int`: the program's exit status, handed back to whoever started it, usually the shell. 0 means success, and anything else means something went wrong: [`code/exit_code.cpp`](code/exit_code.cpp) returns 3, and `echo $?` shows 3 ([`code/output_exit_code.txt`](code/output_exit_code.txt)).

`main` is also the only function allowed to skip its return statement: reaching its closing brace means `return 0`. You can see the compiler's `mov eax,0x0` in [`code/output_main_machine_code.txt`](code/output_main_machine_code.txt). Any other function that promises an `int` and returns nothing has undefined behavior, which is why GCC warns about `mian` in [`code/output_error_misspelled_main.txt`](code/output_error_misspelled_main.txt).

In thirty seconds: an `int`, the exit status, 0 means success, and only `main` gets `return 0` for free.
</details>

## Next

CPP02 · Variables, Types & `sizeof`: how many bytes each type really takes.
