# CPP23 · Constructors, Destructors & Object Lifetime

Episode 23 of *C++ Programming Course - Beginner to Advanced*. A cart with three items at five each, and on this machine, the total is -5. With optimization it's 0, and with another compiler it's 15. An object is put together piece by piece, in a fixed order, and this one gets it wrong. Default constructors, `= default` and `= delete`; the member initializer list, and why the body can be too late; the order trap; `explicit`; destructors, always in reverse; lives drawn as brackets; temporaries, `static` variables and `new`; objects inside objects; a stopwatch that can't forget to stop; `static` members; who calls the destructor; and the empty destructors of older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · A tag that can't forget

A web page is made of tags. `<body>` opens. Inside it, `<header>` opens, and closes. Then `<footer>` opens, and closes. And at the end, `<body>` closes. Tags like these come in pairs, and they have to close in the right order, but people forget. So write a type called `Tag` that can't forget, and a `main` that prints this page:

```
$ ./page
<body>
<header>
Just Known
</header>
<footer>
see you next time
</footer>
</body>
```

<details>
<summary>One solution</summary>

The constructor keeps the name, and prints the opening tag. The destructor prints the closing one. In `main`, the header gets its own pair of braces, so it closes right there. When `main` ends, the footer closes, and then the body: always in reverse. [`code/quiz/tag.cpp`](code/quiz/tag.cpp):

```cpp
#include <print>
#include <string>

class Tag {
public:
    explicit Tag(const std::string& name) : name_{name} {
        std::println("<{}>", name_);
    }
    ~Tag() { std::println("</{}>", name_); }

private:
    std::string name_;
};

int main() {
    Tag body{"body"};
    {
        Tag header{"header"};
        std::println("Just Known");
    }
    Tag footer{"footer"};
    std::println("see you next time");
}
```

There isn't a single closing tag in `main`.
</details>

### 2 · Three types, three mistakes

Three small types, one mistake each. Find all three.

**One:** a box has an area and a side. With a side of 4, the area should be 16. [`code/quiz/box.cpp`](code/quiz/box.cpp):

```cpp
#include <print>

struct Box {
    int area;
    int side;

    explicit Box(int s)
        : side{s}, area{side * side} {}
};

int main() {
    Box box{4};
    std::println("area: {}", box.area);
}
```

**Two:** `main` makes a title with the `Tag` from problem 1, and then prints the text that belongs in it. The first line of `main` is `Tag{"title"};`. The whole file, with an answer to problem 1 in it, is [`code/quiz/title.cpp`](code/quiz/title.cpp).

**Three:** `Scores` gets memory with `new`. The size is right, and it doesn't crash. [`code/quiz/scores.cpp`](code/quiz/scores.cpp):

```cpp
#include <print>

class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}
    int size() const { return size_; }

private:
    int size_;
    int* data_;
};

int main() {
    Scores scores{3};
    std::println("size: {}", scores.size());
}
```

<details>
<summary>The answers</summary>

**One.** Members are made in the order you declare them, not in the order of the list. So `area` is made first, and reads a `side` that has no value yet. That's undefined behavior. On this machine, in this run:

```
$ ./box
area: 822771856
```

Swap the two declarations ([`code/quiz/box_fixed.cpp`](code/quiz/box_fixed.cpp)):

```
$ ./box
area: 16
```

**Two.** The title has no variable name, so it's a temporary, and it closes before the text comes:

```
$ ./title
<title>
</title>
Just Known
```

Give it a name ([`code/quiz/title_fixed.cpp`](code/quiz/title_fixed.cpp)):

```
$ ./title
<title>
Just Known
</title>
```

**Three.** Nobody gives the memory back. The address sanitizer finds the leak ([`code/output_scores.txt`](code/output_scores.txt) has the whole report):

```
$ g++ -std=c++23 -g -fsanitize=address -o scores scores.cpp
$ ./scores
size: 3
...
==428==ERROR: LeakSanitizer: detected memory leaks
Direct leak of 12 byte(s) in 1 object(s) allocated from:
...
    #1 0x000000407658 in Scores::Scores(int) /cpp23/scores.cpp:6
...
SUMMARY: AddressSanitizer: 12 byte(s) leaked in 1 allocation(s).
```

Write a destructor, with `delete[]`, and the leak is gone ([`code/quiz/scores_fixed.cpp`](code/quiz/scores_fixed.cpp)):

```cpp
#include <print>

class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}
    ~Scores() { delete[] data_; }
    int size() const { return size_; }

private:
    int size_;
    int* data_;
};

int main() {
    Scores scores{3};
    std::println("size: {}", scores.size());
}
```

But that class still isn't safe: copy one, and it goes wrong. That's the next episode.
</details>

Two more problems, without an answer, are in [`code/README.md`](code/README.md).

## Interview corner

**What does this program print?** Say all five lines out loud. [`code/interview/duo.cpp`](code/interview/duo.cpp):

```cpp
#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

struct Duo {
    Noisy ada;
    Noisy ben;

    Duo() : ben{"Ben"}, ada{"Ada"} {
        std::println("duo: ready");
    }
};

int main() {
    Duo duo;
}
```

<details>
<summary>The answer</summary>

```
$ ./duo
Ada: hello
Ben: hello
duo: ready
Ben: goodbye
Ada: goodbye
```

The order of the declarations counts, not the list in the constructor. Then the body runs. And at the end, it all goes in reverse.
</details>

**Round two: in which order do these four say goodbye?** `Noisy` is the same as above, and this is [`code/interview/four.cpp`](code/interview/four.cpp):

```cpp
#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

int main() {
    Noisy ada{"Ada"};
    Noisy{"Ben"};
    static Noisy cleo{"Cleo"};
    Noisy dan{"Dan"};
}
```

<details>
<summary>A strong answer</summary>

Ben goes first: he's a temporary, and his line ends before Cleo is even born. When `main` ends, Dan goes, then Ada. Cleo is `static`, so she's last.

```
$ ./four
Ada: hello
Ben: hello
Ben: goodbye
Cleo: hello
Dan: hello
Dan: goodbye
Ada: goodbye
Cleo: goodbye
```

And here's the whole rule. Members are made in the order they're declared, then the body runs. Destruction is the exact reverse. A local ends at its closing brace, a temporary usually at the semicolon, a `static` one after `main`, and an object made with `new` when you delete it.
</details>

## Next

CPP24 · Copying Objects & the Rule of Three: one equals sign, and the program crashes.
