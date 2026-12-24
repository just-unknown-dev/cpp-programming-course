# CPP19 · Dynamic Memory: new, delete & What Goes Wrong

Episode 19 of *C++ Programming Course - Beginner to Advanced*. A program finds the best score in a quiz, a hundred thousand times. It's right every time, there's no warning and no crash, and it starts with 3 MB of memory and ends with almost 400. `new` and `delete`; a value that outlives its function; a size you only learn while the program runs; the leak, and how the address sanitizer finds it; when a leak hurts; how the allocator hands out memory; use after free; double free; the wrong `delete`; whose job it is to give the memory back; and `malloc` and `free` in older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

Many of these programs are broken on purpose. Some of them have undefined behavior: what they print is what these compilers did on one machine, and another compiler, version or day can give something else.

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Which ones leak?

Three short functions: `new_record`, `hand_over` and `last_place`. Which ones leak? Decide before you look. [`code/problems/leaks.cpp`](code/problems/leaks.cpp):

```cpp
#include <print>

int* make_scores(int n) { return new int[n]{}; }

void new_record() {
    int* record = new int{80};
    record = new int{95};
    std::println("record: {}", *record);
    delete record;
}

void hand_over() {
    int* ada = new int{95};
    int* winner = ada;
    ada = nullptr;
    std::println("winner: {}", *winner);
    delete winner;
}

void last_place() {
    int* scores = make_scores(5);
    std::println("last: {}", scores[4]);
}

int main() {
    new_record();
    hand_over();
    last_place();
}
```

<details>
<summary>The answer</summary>

`new_record` and `last_place`.

- `new_record` wrote the new address over the old one, so nobody can give the first block back.
- `hand_over` is fine: two pointers, one block, one `delete`.
- `last_place` never says `new`. But `make_scores` does, and it returned the only pointer. Whoever gets the last one has to give the memory back.

The sanitizer agrees: two leaks, 24 bytes. The rows that matter ([`code/output_leaks_asan.txt`](code/output_leaks_asan.txt) has all of them):

```
$ g++ -std=c++23 -g -fsanitize=address -o leaks leaks.cpp
$ ./leaks
...
==329==ERROR: LeakSanitizer: detected memory leaks
Direct leak of 20 byte(s) in 1 object(s) allocated from:
...
    #1 0x000000404748 in make_scores(int) /cpp19/leaks.cpp:3
    #2 0x000000404c49 in last_place() /cpp19/leaks.cpp:21
...
Direct leak of 4 byte(s) in 1 object(s) allocated from:
...
    #1 0x00000040483f in new_record() /cpp19/leaks.cpp:6
...
SUMMARY: AddressSanitizer: 24 byte(s) leaked in 2 allocation(s).
```

Fixed, and the sanitizer has nothing to report ([`code/problems/leaks_fixed.cpp`](code/problems/leaks_fixed.cpp)):

```cpp
#include <print>
#include <vector>

void new_record() {
    int* record = new int{80};
    *record = 95;
    std::println("record: {}", *record);
    delete record;
}

void hand_over() {
    int* ada = new int{95};
    int* winner = ada;
    ada = nullptr;
    std::println("winner: {}", *winner);
    delete winner;
}

void last_place() {
    std::vector<int> scores(5);
    std::println("last: {}", scores.back());
}

int main() {
    new_record();
    hand_over();
    last_place();
}
```

```
$ ./leaks
record: 95
winner: 95
last: 0
```
</details>

### 2 · Fix the quiz

This is the program from the start. `best_of` gives its memory back at the end, but with a hundred points it leaves early, and skips the `delete[]`. Fix it: first by hand, then without any `delete`. [`code/quiz_stats.cpp`](code/quiz_stats.cpp):

```cpp
#include <algorithm>
#include <fstream>
#include <print>
#include <string>

// How much memory this program uses right now (Linux).
int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

// The best score in a quiz with n players.
int best_of(int n) {
    int* scores = new int[n];
    for (int i = 0; i < n; ++i) scores[i] = i % 101;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100) return 100;  // unbeatable
        best = std::max(best, scores[i]);
    }
    delete[] scores;
    return best;
}

int main() {
    std::println("start: {} MB", memory_mb());
    for (int quiz = 1; quiz <= 100'000; ++quiz) {
        int best = best_of(1'000);
        if (quiz % 20'000 != 0) continue;
        std::println("best: {}, {} MB", best, memory_mb());
    }
}
```

```
$ ./quiz_stats
start: 3 MB
best: 100, 80 MB
best: 100, 156 MB
best: 100, 233 MB
best: 100, 309 MB
best: 100, 386 MB
```

(It reads its own memory use from Linux. On other systems, it prints 0 MB in every row.)

<details>
<summary>By hand</summary>

The early `return` needs its own `delete[]`, right before it. [`code/quiz_stats_byhand.cpp`](code/quiz_stats_byhand.cpp):

```cpp
#include <algorithm>
#include <fstream>
#include <print>
#include <string>

// How much memory this program uses right now (Linux).
int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

// The best score in a quiz with n players.
int best_of(int n) {
    int* scores = new int[n];
    for (int i = 0; i < n; ++i) scores[i] = i % 101;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100) {
            delete[] scores;
            return 100;  // unbeatable
        }
        best = std::max(best, scores[i]);
    }
    delete[] scores;
    return best;
}

int main() {
    std::println("start: {} MB", memory_mb());
    for (int quiz = 1; quiz <= 100'000; ++quiz) {
        int best = best_of(1'000);
        if (quiz % 20'000 != 0) continue;
        std::println("best: {}, {} MB", best, memory_mb());
    }
}
```

```
$ ./quiz_stats
start: 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
```

Now both ways out give the memory back. That's correct, until somebody adds a third way out, and forgets.
</details>

<details>
<summary>Better: a vector</summary>

A vector with `n` scores asks for the memory, and gives it back when the function ends, whichever way out you take. [`code/quiz_stats_vector.cpp`](code/quiz_stats_vector.cpp):

```cpp
#include <algorithm>
#include <fstream>
#include <print>
#include <string>
#include <vector>

// How much memory this program uses right now (Linux).
int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

// The best score in a quiz with n players.
int best_of(int n) {
    std::vector<int> scores(n);
    for (int i = 0; i < n; ++i) scores[i] = i % 101;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        if (scores[i] == 100) return 100;  // unbeatable
        best = std::max(best, scores[i]);
    }
    return best;
}

int main() {
    std::println("start: {} MB", memory_mb());
    for (int quiz = 1; quiz <= 100'000; ++quiz) {
        int best = best_of(1'000);
        if (quiz % 20'000 != 0) continue;
        std::println("best: {}, {} MB", best, memory_mb());
    }
}
```

```
$ ./quiz_stats
start: 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
best: 100, 3 MB
```

No `new`, no `delete`. The best `new` is the one you don't write.
</details>

## Interview corner

**What's the difference between the stack and the heap?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

The main difference is who cleans up. The stack does that by itself: when a function returns, its frame is gone. It's fast: making room is a single instruction. But it's small, and the compiler has to know the size of everything in it.

The heap is for the rest: big things, sizes you only learn while the program runs, and things that outlive their function. It costs a bit more, because the allocator has to find a free block. And somebody has to give it back, exactly once. If nobody does, it leaks. Give it back twice, or use it after it's gone, and that's undefined behavior.

So I start with local variables and vectors, and I don't write `new` by hand.
</details>

## Next

CPP20 · RAII & Smart Pointers: the same program, with no `delete` anywhere, and no leak.
