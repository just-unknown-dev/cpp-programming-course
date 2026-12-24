# CPP16 · Stack, Heap & Memory Layout

Episode 16 of *C++ Programming Course - Beginner to Advanced*, and the start of Act III. A struct with one byte, eight bytes and four bytes should take 13. C++ says 24, and if you move one line, 16. Memory as one long row of bytes; the map of a running program: the code, static memory, the heap and the stack; which addresses change in every run; the size of a stack frame, and where an endless recursion has to crash; an array that's too big for the stack; the heap as a locker room; why short strings need no locker; `static`, and how long things live; alignment and padding; what room costs on the stack and on the heap; and `#pragma pack` in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · How big is it?

How big are these three structs? `One` has a `bool`, an `int`, and another `bool`. `Two` has the same three, with the `int` first. `Three` has a string and an `int`. A `bool` is one byte, and a string is 32 here. Decide before you look. [`code/quiz/sizes.cpp`](code/quiz/sizes.cpp):

```cpp
#include <print>
#include <string>

struct One {
    bool won;
    int points;
    bool lost;
};

struct Two {
    int points;
    bool won;
    bool lost;
};

struct Three {
    std::string name;
    int age;
};

int main() {
    std::println("One:   {} bytes", sizeof(One));
    std::println("Two:   {} bytes", sizeof(Two));
    std::println("Three: {} bytes", sizeof(Three));
}
```

<details>
<summary>The answer</summary>

```
$ ./sizes
One:   12 bytes
Two:   8 bytes
Three: 40 bytes
```

In the first two, the biggest member is an `int`, so picture shelves that are four bytes wide. `One` needs three of them: 12 bytes. In `Two`, the `bool`s share a shelf: 8. `Three` has 36 bytes of data, but a string holds an address, which wants a multiple of eight. So the size is rounded up to 40.

These are the sizes on 64-bit Linux, with GCC's library. With `clang++` and its library, a string is smaller, and `Three` takes 32 bytes ([`code/output_quiz_sizes_clang.txt`](code/output_quiz_sizes_clang.txt)).
</details>

### 2 · Where does it live?

On the stack, on the heap, or in static memory? Where are `games`, `round` and `best`? Where's the vector itself, and its first number? And where's the G of `Grace`? [`code/quiz/places.cpp`](code/quiz/places.cpp):

```cpp
#include <print>
#include <string>
#include <string_view>
#include <vector>

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

int games = 0;

void play(int round) {
    static int best = 0;
    std::vector<int> points(5);
    std::string name = "Grace";

    show("games", &games);
    show("round", &round);
    show("best", &best);
    show("points", &points);
    show("points[0]", &points[0]);
    show("name[0]", &name[0]);
}

int main() {
    play(1);
}
```

<details>
<summary>The answer</summary>

- `games` and `best` are in static memory.
- `round` and the vector itself are on the stack.
- The vector's first number is on the heap.
- And the G? On the stack: five letters fit inside the string itself.

The addresses agree. On this machine, static memory comes first, then the heap, and the stack is far, far up:

```
$ ./places
games      0x42b244
round      0x7ffd503f50cc
best       0x42b248
points     0x7ffd503f50f0
points[0]  0x2a0802b0
name[0]    0x7ffd503f50e0
```

Your addresses will be different. The map stays the same.
</details>

## Interview corner

**Why is this struct 24 bytes?** Try answering out loud in thirty seconds. [`code/item.cpp`](code/item.cpp):

```cpp
#include <print>

struct Item {
    char grade;
    double price;
    int count;
};

int main() {
    std::println("{} bytes", sizeof(Item));
}
```

```
$ ./item
24 bytes
```

<details>
<summary>A strong answer</summary>

Every type has an alignment: a `double` usually has to start at a multiple of eight. The members stay in the order I wrote them. So after the one-byte `grade`, there are seven bytes of padding before `price`. At the end, the size is rounded up to 24, so that every item in an array is aligned.

With the biggest member first, it's 16. [`code/shelves.cpp`](code/shelves.cpp) and [`code/shelves_sorted.cpp`](code/shelves_sorted.cpp) print where each member starts:

```
$ ./shelves
grade: byte 0
price: byte 8
count: byte 16
24 bytes in all
```

```
$ ./shelves_sorted
price: byte 0
count: byte 8
grade: byte 12
16 bytes in all
```

The next question might be: stack or heap? The stack is fast and small, and cleans up by itself when a function returns. The heap is big, and costs a bit more. Things stay there until somebody gives them back.
</details>

## Next

CPP17 · Pointers & Arrays: the same array is 20 bytes in `main`, and 8 bytes inside a function.
