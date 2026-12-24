# CPP20 · RAII & Smart Pointers

Episode 20 of *C++ Programming Course - Beginner to Advanced*. The quiz from the last episode lost almost 400 MB. Here it is again, with the same early exit and no `delete` anywhere, and it stays at 3 MB. Cleanup that runs on every way out of a function (that's RAII); `std::unique_ptr`, one owner, and why you can't copy it; handing it over with `std::move`; function types that say who owns something; `std::shared_ptr`, and where its count lives; two objects that own each other, and `std::weak_ptr`; which one to take; what they cost; and `auto_ptr` in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · A tiny unique_ptr

`Owner` is a tiny `unique_ptr`, for one `int`. It has a pointer inside, and two special functions. The first, with the same name as the struct, is a constructor: it runs when an `Owner` is made, and it asks for the memory. The one with the tilde in front is the destructor: it gives the memory back.

`main` makes `ada`, with 95, and then a copy of `ada`, called `winner`. It compiles without a warning. What goes wrong, and how do you fix it? [`code/owner.cpp`](code/owner.cpp):

```cpp
#include <print>

struct Owner {
    int* note;
    Owner(int value) { note = new int{value}; }
    ~Owner() { delete note; }
};

int main() {
    Owner ada{95};
    Owner winner = ada;
    std::println("winner: {}", *winner.note);
}
```

<details>
<summary>What goes wrong</summary>

On this machine, it prints 95, and then it dies:

```
$ ./owner
winner: 95
free(): double free detected in tcache 2
Aborted (core dumped)
```

The copy has copied the pointer, but not the memory. Now two pointers have the same address, and at the end of `main`, both of them give it back. That's a double free, and undefined behavior.
</details>

<details>
<summary>One solution</summary>

Forbid the copy: `= delete`. One line for the copy, and one for the equals sign between two owners. [`code/owner_fixed.cpp`](code/owner_fixed.cpp):

```cpp
#include <print>

struct Owner {
    int* note;
    Owner(int value) { note = new int{value}; }
    ~Owner() { delete note; }
    Owner(const Owner&) = delete;
    Owner& operator=(const Owner&) = delete;
};

int main() {
    Owner ada{95};
    std::println("ada: {}", *ada.note);
}
```

Now the mistake doesn't compile ([`code/errors/owner_copy.cpp`](code/errors/owner_copy.cpp) tries both). From [`code/output_owner_copy.txt`](code/output_owner_copy.txt):

```
$ g++ -std=c++23 -o owner owner_copy.cpp
...
owner_copy.cpp:13:20: error: use of deleted function 'Owner::Owner(const Owner&)'
   13 |     Owner winner = ada;
...
owner_copy.cpp:15:11: error: use of deleted function 'Owner& Owner::operator=(const Owner&)'
   15 |     ben = ada;
...
```

The real `unique_ptr` can also be moved, and it works for every type. But this is what's inside. In your own programs, take `std::unique_ptr`.
</details>

### 2 · Which one would you take?

A `std::vector`, a `unique_ptr`, a `shared_ptr`, a `weak_ptr`, or a reference?

1. Quiz scores, and you only learn how many while the program runs.
2. A big level in a game, until the next level takes its place.
3. A function that prints a player's name.
4. A photo that's in three albums, and goes away with the last one.

<details>
<summary>The answer</summary>

1. A vector. It handles the size and the memory.
2. A `unique_ptr`. The game is the only owner, and when the next level comes in, the old one is given back.
3. No pointer. It only looks, so a reference is enough.
4. A `shared_ptr`. Three owners, and the last album takes the photo with it.

All four in one program, [`code/problems/which.cpp`](code/problems/which.cpp):

```cpp
#include <memory>
#include <print>
#include <string>
#include <vector>

struct Level {
    int number;
    ~Level() { std::println("level {} is gone", number); }
};

struct Photo {
    ~Photo() { std::println("the photo is gone"); }
};

struct Album { std::shared_ptr<Photo> photo; };

// 3: it only looks
void print_name(const std::string& name) {
    std::println("{}", name);
}

int main() {
    // 1: how many is only known while it runs
    int n = 30;
    std::vector<int> scores(n);
    std::println("{} scores", scores.size());

    // 2: one owner, replaced by the next one
    auto level = std::make_unique<Level>(1);
    level = std::make_unique<Level>(2);

    print_name("Grace");

    // 4: it goes with the last album
    auto photo = std::make_shared<Photo>();
    std::vector<Album> albums = {{photo}, {photo}, {photo}};
    photo.reset();
    std::println("owners: {}", albums[0].photo.use_count());
    albums.clear();
}
```

```
$ ./which
30 scores
level 1 is gone
Grace
owners: 3
the photo is gone
level 2 is gone
```
</details>

## Interview corner

**`unique_ptr` or `shared_ptr`: when do you use which?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The question is who owns the object. With a `unique_ptr`, it's exactly one. You can't copy it, only move it. It's as small as a plain pointer, and it usually costs nothing extra. That's my default.

With a `shared_ptr`, there are several owners. They share a control block on the heap, with the count in it, and at zero, the object goes away. The price is a second pointer, and some work for every copy. And two objects that own each other never go away, so one of them needs a `weak_ptr`.

And a `unique_ptr` can become a `shared_ptr` later. The other way round doesn't work.
</details>

## Next

CPP21 · Project: A Linked List from Scratch: a million nodes, every one of them right, and a crash after the very last line.
