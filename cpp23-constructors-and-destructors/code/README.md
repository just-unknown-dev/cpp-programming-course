# CPP23 · Constructors, Destructors & Object Lifetime · code

Everything CPP23 shows on screen, built and run in the series image `justknown/cpp-course:1` (GCC 16.2.0, Clang 23.1.8; exact versions in `TOOLCHAIN.txt`). Saved runs were made on 2026-12-23.

Two examples run through the folder: a `Cart`, for how an object is born, and `Noisy`, a type that says hello and goodbye, for its whole life.

## The talking type

`noisy.cpp` holds the type `Noisy`, and every other file that uses it has the very same 8 lines (`captain_body.cpp` and `captain_list.cpp` add one constructor):

```cpp
struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};
```

Copy it into your own programs to see when objects come and go. The next two episodes extend it, one constructor each, between the first constructor and the destructor:

- CPP24, when it's copied: `Noisy(const Noisy& other) : name{other.name} { std::println("{}: copied", name); }`
- CPP25, when it's moved: the same idea, and it prints `moved`.

As it stands, a copy of a `Noisy` says no hello, but it does say goodbye. Until CPP24, don't copy one and count.

The class style is CPP22's (`cpp22-structs-and-classes/code/README.md`), plus one rule: **constructors with one parameter are `explicit`**. `cart.cpp`, `checkout.cpp` and their relatives leave it out until the episode gets to it.

## The files

| File | What it is | Saved run |
|---|---|---|
| `cart.cpp` | Three items at five each, and the total is wrong: `total` is declared before `count` | `output_cart.txt`; `-O2`: `output_cart_O2.txt`; clang++ `-O2`: `output_cart_clang_O2.txt`; six builds, three runs each: `output_cart_builds.txt`; the warnings: `output_cart_warnings.txt` |
| `cart_fixed.cpp` | The two lines swapped | `output_cart_fixed.txt`, `output_cart_fixed_builds.txt` |
| `errors/no_default.cpp`, `defaults.cpp`, `errors/deleted.cpp` | An empty cart: no default constructor, `= default`, `= delete` | `output_no_default.txt`, `output_defaults.txt`, `output_deleted.txt` |
| `captain_body.cpp`, `captain_list.cpp` | A member set in the body (two objects are made), and in the list (one) | `output_captain_body.txt`, `output_captain_list.txt` |
| `errors/ticket.cpp`, `errors/captain_none.cpp` | Members that can't wait for the body: a `const` one, and one without a default constructor | `output_ticket.txt`, `output_captain_none.txt` (clang++) |
| `checkout.cpp`, `errors/checkout_explicit.cpp` | A number silently turns into a cart; with `explicit` it doesn't | `output_checkout.txt`, `output_checkout_explicit.txt` |
| `noisy.cpp`, `scopes.cpp` | Local objects die in reverse, at the closing brace of their block | `output_noisy.txt`, `output_scopes.txt` |
| `visit.cpp` | The destructor runs after an early `return`, too | `output_visit.txt` |
| `temporary.cpp` | An object without a name dies at the semicolon, the end of its line | `output_temporary.txt` |
| `host.cpp` | A `static` local: made once, gone after `main` | `output_host.txt` |
| `heap.cpp` | Behind `new`, it lives until `delete`. Ben is never deleted | `output_heap.txt`; the leak: `output_heap_asan.txt` |
| `house.cpp` | Members first, then the body; at the end, backwards | `output_house.txt` |
| `stopwatch.cpp` | A destructor with a job: it prints how long its scope took | `output_stopwatch.txt` |
| `guests.cpp` | A `static` member counts the objects that are alive | `output_guests.txt` |
| `door.cpp`, `door_main.cpp` | The destructor calls in the machine code (`-O1`) | `output_door_asm.txt`, with addresses: `output_door_addresses.txt` |
| `older.cpp`, `older_now.cpp` | The same class, then and now (both build without a warning, and print nothing) | `output_older.txt` |
| `older_moves.cpp` | An empty destructor switches moving off (CPP25) | `output_older_moves.txt` |
| `quiz/` | The problems and their answers | `output_tag.txt`, `output_box*.txt`, `output_title*.txt`, `output_scores*.txt` |
| `interview/duo.cpp`, `interview/four.cpp` | What does this print? | `output_duo.txt`, `output_four.txt` |
| `errors/parens.cpp` | Not in the video: see "Good to know" | `output_parens.txt` |
| `short/total.cpp`, `short/total_fixed.cpp` | The Short | `output_short_*.txt` |

## Problem time

1. Write a type `Tag` for web pages: it prints `<body>` when it's made, and `</body>` when it's gone, so nobody can forget to close one. (An answer, with a `main` to try it: `quiz/tag.cpp`.)
2. Three small types, one mistake each: `quiz/box.cpp`, `quiz/title.cpp`, `quiz/scores.cpp`. (Answers: the `_fixed.cpp` files next to them.)
3. For more: make the page of problem 1 print each tag two spaces further in than the tag around it. A `static` member that knows how deep we are is enough, and the destructor has to do its part.
4. Harder: in `guests.cpp`, add the line `Guest twin = ada;` right after `Guest ben;` and run it again. It prints 0, 2 and 0, but Ada is still here at the end. Who was never counted? (The answer is the next episode.)

## Good to know

- Reading a member before it has a value is undefined behavior. `output_cart_builds.txt` shows what six builds did with it on one machine: -5, 0, a number that changes with every run, and 15. Yours can differ. `quiz/box.cpp` and `short/total.cpp` do the same, on purpose.
- `g++` warns about the wrong order with `-Wall` (`-Wreorder`, `-Wuninitialized`). `clang++` names the read without any option.
- **Empty parentheses don't make an object.** `Cart empty();` declares a function called `empty` that returns a `Cart` (`errors/parens.cpp`). Write `Cart empty;` or `Cart empty{};`.
- The body of a constructor is too late for a `const` member or a reference. The list isn't, and neither is a default value next to the member: `const int number = 17;`.
- `= default` only brings back the constructor that C++ would have written. An `int` member without a default value (`= 0`) still starts with whatever was in that memory: `Cart cart;` doesn't set it, `Cart cart{};` sets it to zero, as long as you haven't written that constructor yourself.
- A constructor that takes several values can also be `explicit`: then `f({1, 2})` no longer works. The usual habit is about one value.
- A temporary lives until the end of the whole expression, which is usually the end of its line. A `const&` variable that is bound to it directly keeps it alive for longer (CPP18).
- A `static` local is made when the program gets to its line for the first time. If it never does, it's never made and never says goodbye.
- Destructors don't run if the program is stopped hard: `std::abort`, a failed `assert`, a crash. `std::exit` runs those of static objects, but not those of local ones.
- `quiz/scores_fixed.cpp` cleans up, but copying a `Scores` still goes wrong. That's CPP24.
- Don't copy a `Tag` or a `Stopwatch` either: the copy would close its tag, or report its time, a second time. A type like that usually switches copying off, with `= delete` (CPP20, CPP24).
- `static inline int here_ = 0;` needs C++17. In older code, the member is declared in the class and gets its value in one `.cpp` file.
- The numbers in `output_box.txt` and `output_short_total.txt`, the milliseconds in `output_stopwatch.txt` and the addresses in the sanitizer reports change from run to run. The episode says no measured time out loud except "zero milliseconds", so there's no `run_speed.sh`.

`make_cpp23_data.py` turned these saved runs into the video's data file (and checks the narrated numbers against them). It isn't needed to run the examples and won't run outside the video project.

Reproduce from this folder (Git Bash on Windows: prefix `MSYS_NO_PATHCONV=1` and use `"$(pwd -W)"`):

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
```

The two extra options are for the sanitizer. `run.sh` builds every program in a scratch folder, `/cpp23`, so each command reads exactly as on screen. It takes a few minutes.
