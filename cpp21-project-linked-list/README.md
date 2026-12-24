# CPP21 · Project: A Linked List from Scratch

Episode 21 of *C++ Programming Course - Beginner to Advanced*, and the project of Act III. A million numbers, each with its own place in memory, and only a chain of pointers holds them together. The program adds them up, prints the right sum, prints "done", and crashes. We build that chain in six steps: three nodes by hand; `push_front`, and why the order of its lines matters; one walk for `size`, `find` and `push_back`; `remove`, with the tests first; `clear`, after the sanitizer has found nine lost nodes; and the same list with `std::unique_ptr`. Then the crash, explained and fixed; four classic interview problems; and a race against `std::vector`.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Build it and run it

The finished project is [`code/linked_list/`](code/linked_list/). It needs a compiler with C++23's `<print>` (GCC 14 or newer, for example), and GoogleTest for the tests; the course image has both. From inside it, the demo:

```
g++ -std=c++23 -Wall -Wextra -o demo demo.cpp list.cpp
./demo
```

```
$ ./demo
72 -> 85 -> 90
72 -> 85 -> 90 -> 99
size: 4
85? true
50? false
(empty)
```

The tests get their `main` from GoogleTest, and the next command builds every `.cpp` file in the folder. So move `demo.cpp`, which has its own `main`, out of the folder first ([`code/run.sh`](code/run.sh) does it in a copy). With the address sanitizer on:

```
g++ -std=c++23 -g -fsanitize=address -o tests *.cpp -lgtest_main -lgtest
./tests --gtest_brief=1
```

```
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
[==========] 13 tests from 5 test suites ran. (1 ms total)
[  PASSED  ] 13 tests.
$ echo $?
0
```

What each file does:

| File | What it does |
|---|---|
| [`list.hpp`](code/linked_list/list.hpp), [`list.cpp`](code/linked_list/list.cpp) | the list: `Node`, `push_front`, `push_back`, `size`, `find`, `remove` and `clear`; `make_list` and `text` are helpers for the tests |
| [`classics.hpp`](code/linked_list/classics.hpp), [`classics.cpp`](code/linked_list/classics.cpp) | the answers to the four problems below: `reverse`, `middle`, `has_loop` and `merge` |
| [`demo.cpp`](code/linked_list/demo.cpp) | a small program that uses the list |
| [`list_test.cpp`](code/linked_list/list_test.cpp), [`classics_test.cpp`](code/linked_list/classics_test.cpp) | the tests, with GoogleTest: four for `remove`, nine for the problems |

It was built in steps, and some of them are broken on purpose:

| File | What it does |
|---|---|
| [`code/three.cpp`](code/three.cpp) | step 1: three nodes, linked by hand, and the walk |
| [`code/wrong_order.cpp`](code/wrong_order.cpp) | step 2 with the last two lines of `push_front` swapped: three nodes are lost |
| [`code/stages/1_no_clear/`](code/stages/1_no_clear/) | after step 4: the four tests are green, and nine nodes are lost |
| [`code/stages/2_too_early/`](code/stages/2_too_early/) | `remove` with its `delete` too early: a use after free |
| [`code/linked_list/`](code/linked_list/) | after step 5: with `clear`, nothing is lost |
| [`code/smart_list/`](code/smart_list/) | step 6: the same list with `std::unique_ptr`, without `new` and `delete`; its four tests build with the same command |
| [`code/million.cpp`](code/million.cpp), [`code/million_fixed.cpp`](code/million_fixed.cpp) | a million nodes: the crash after "done", and the fix, which takes the list apart one node at a time |
| [`code/one_file.cpp`](code/one_file.cpp) | everything in one file, with a small demo |

**What to try next:** write `reverse` for `smart_list/`, where every node owns the next one. Add `insert_after`, which puts a value right behind a node you already have. Or swap the last two lines of `push_front` in `smart_list/`, run the tests, and read what the sanitizer says.

## Problem time

Four classics, with plain pointers. Draw each one before you write it.

### 1 · Turn it around

Reverse a list, with no new nodes: `64 -> 72 -> 85 -> 90 -> 99` becomes `99 -> 90 -> 85 -> 72 -> 64`. The function gets the first node, and returns the new first one.

<details>
<summary>One solution</summary>

Look at one node. Its pointer leads forward, and it should lead back. But that pointer is the only way to the rest of the list, so you need three:

- `before`: the part that's already turned
- `head`: the node we're at
- `after`: keeps the rest safe

Then it's the same for every node: save `after`, turn the pointer, and move one stop on. At the end, `before` is on 99, the new first node. One walk, and no extra memory.
</details>

### 2 · Find the middle

You could count the nodes, and then walk half of them. Do it in one walk.

<details>
<summary>One solution</summary>

Two runners. The slow one goes one stop at a time, and the fast one takes two. When the fast one is at the end, the slow one is halfway. For `64 -> 72 -> 85 -> 90 -> 99`, that's 85. With four nodes, there are two in the middle, and this code gives you the second one.
</details>

### 3 · Does it ever end?

Take a list of eight nodes, where the last one leads back to the third. Walk along it, and you'll never see `nullptr`. How do you find out, without writing down every node you've seen?

<details>
<summary>One solution</summary>

The same two runners. If there's an end, the fast one gets there. If there's a loop, the fast one ends up chasing the slow one in circles. With every step, the fast one goes two stops, the slow one goes one, and the gap gets smaller by exactly one. It can't jump over zero, so they meet. [`code/floyd.cpp`](code/floyd.cpp) shows it step by step:

```
$ ./floyd
slow 2, fast 3
slow 3, fast 5
slow 4, fast 7
slow 5, fast 3
slow 6, fast 5
slow 7, fast 7
they meet: a loop
```

It's called Floyd's algorithm, and in code, it's the last problem with one line more.
</details>

### 4 · Merge two sorted lists

`64 -> 85 -> 99` and `72 -> 90` are both sorted. Make them one sorted list.

<details>
<summary>One solution</summary>

The smallest value has to be one of the two in front. So compare those two, and hang the smaller one onto the result. Then compare again. When one list runs out, add the rest of the other one: it's already sorted.

One trick helps: a dummy node in front of the result, so the first value isn't a special case.
</details>

### All four, in code

<details>
<summary>The code</summary>

[`code/linked_list/classics.cpp`](code/linked_list/classics.cpp):

```cpp
#include "classics.hpp"

Node* reverse(Node* head) {
    Node* before = nullptr;
    while (head != nullptr) {
        Node* after = head->next;
        head->next = before;
        before = head;
        head = after;
    }
    return before;
}

Node* middle(Node* head) {
    Node* slow = head;
    Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}

bool has_loop(const Node* head) {
    const Node* slow = head;
    const Node* fast = head;
    while (fast != nullptr && fast->next != nullptr) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;
    }
    return false;
}

Node* merge(Node* a, Node* b) {
    Node start{0, nullptr};  // a stop before the first one
    Node* last = &start;
    while (a != nullptr && b != nullptr) {
        if (a->value <= b->value) {
            last->next = a;
            a = a->next;
        } else {
            last->next = b;
            b = b->next;
        }
        last = last->next;
    }
    last->next = a != nullptr ? a : b;
    return start.next;
}
```

The tests are in [`code/linked_list/classics_test.cpp`](code/linked_list/classics_test.cpp).
</details>

## Interview corner

**Array or linked list: when do you take which?** Try answering out loud in thirty seconds.

<details>
<summary>A strong answer</summary>

An array keeps its elements side by side. So I can jump to any of them, and a walk is fast, because neighbors come into the processor together. But to put something in the middle, I have to move everything behind it.

In a linked list, every element has its own node, with a pointer to the next. To add or remove one, I only change one or two pointers. But first, I have to walk there.

So my default is a vector. I take a list when I keep pointers to the elements, and often add or remove right there.

Here's how much the walk matters. Adding up ten million `int`s, on this machine: a vector, a list whose nodes are neighbors, and a list in random order ([`code/speed/`](code/speed/); more runs in [`code/output_speed_runs.txt`](code/output_speed_runs.txt)):

```
$ ./vector
vector: 495000000 in 4.3 ms
$ ./list
list, in order: 495000000 in 30.7 ms
$ ./list scattered
list, scattered: 495000000 in 1462.0 ms
```
</details>

## Next

CPP22 · Structs & Classes: Your Own Types: a fraction with a zero at the bottom, that nobody stopped.
