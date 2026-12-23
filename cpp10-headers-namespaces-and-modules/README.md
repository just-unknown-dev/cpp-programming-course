# CPP10 · Headers, Multiple Files, Namespaces & Modules

Episode 10 of *C++ Programming Course - Beginner to Advanced*. Add one line, `using namespace std;`, and a working program stops compiling. Splitting a program into headers and source files; what `#include` really does; `#pragma once`; "redefinition" and "multiple definition", and `inline`; namespaces, and what `using namespace std` pulls in; unnamed namespaces; `import std;` and a module of your own; and the include guards and `static` functions of older code.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Problem time

### 1 · Header or source file?

Six pieces of a small library. Which go in the header, and which in the source file?

1. a declaration: `int square(int x);`
2. the body of `square`
3. `inline int half(int x) { return x / 2; }`
4. `constexpr int max_players = 4;`
5. a helper in an unnamed namespace
6. `using namespace std;`

Decide before you look.

<details>
<summary>One solution</summary>

1. The header: every file that calls `square` needs the promise.
2. The source file: an ordinary function is defined once.
3. The header: an `inline` function may be defined in every file that includes it.
4. The header, too: each file gets its own private copy.
5. The source file: it's for that file only.
6. Never in a header: every file that includes it would get it as well.

The header, [`code/sorting/kit.hpp`](code/sorting/kit.hpp):

```cpp
#pragma once

constexpr int max_players = 4;

int square(int x);

inline int half(int x) {
    return x / 2;
}
```

The source file, [`code/sorting/kit.cpp`](code/sorting/kit.cpp):

```cpp
#include "kit.hpp"

namespace {
    int times(int a, int b) {
        return a * b;
    }
}

int square(int x) {
    return times(x, x);
}
```

With [`code/sorting/main.cpp`](code/sorting/main.cpp):

```
$ g++ -std=c++23 -Wall -o app main.cpp kit.cpp
$ ./app
4 36 3
```
</details>

### 2 · Build a library

Take the prime check from episode 5 and the greatest common divisor from episode 6. Put both in a namespace called `mathx`, in a library of their own, and use them from two programs.

<details>
<summary>One solution</summary>

The header has two declarations, inside the namespace ([`code/library/mathx.hpp`](code/library/mathx.hpp)):

```cpp
#pragma once

namespace mathx {
    long long gcd(long long a, long long b);
    bool is_prime(long long n);
}
```

Each source file includes it, and defines one function ([`code/library/gcd.cpp`](code/library/gcd.cpp), [`code/library/prime.cpp`](code/library/prime.cpp)):

```cpp
#include "mathx.hpp"

long long mathx::gcd(long long a, long long b) {
    while (b != 0) {
        long long rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}
```

```cpp
#include "mathx.hpp"

bool mathx::is_prime(long long n) {
    if (n < 2) return false;
    for (long long d = 2; d * d <= n; ++d) {
        if (n % d == 0) return false;
    }
    return true;
}
```

[`code/library/primes.cpp`](code/library/primes.cpp) lists the primes below 30, and [`code/library/fraction.cpp`](code/library/fraction.cpp) simplifies a fraction:

```
$ g++ -std=c++23 -Wall -c gcd.cpp prime.cpp
$ ar rcs libmathx.a gcd.o prime.o
$ g++ -std=c++23 -Wall -o primes primes.cpp libmathx.a
$ ./primes
2 3 5 7 11 13 17 19 23 29 
$ g++ -std=c++23 -Wall -o fraction fraction.cpp libmathx.a
$ ./fraction
84/126 = 2/3
```

Two programs, one library, and nothing copied.
</details>

## Interview corner

**This header defines `greet`, and its first line is `#pragma once`. Two source files include it. Both compile, and then the link fails. Why doesn't `#pragma once` help, and what are two ways to fix it?** Try answering out loud in thirty seconds.

[`code/interview/greet.hpp`](code/interview/greet.hpp):

```cpp
#pragma once
#include <print>

void greet() {
    std::println("Hello!");
}
```

```
$ g++ -std=c++23 -c main.cpp party.cpp
$ g++ -std=c++23 -o app main.o party.o
/usr/bin/ld: party.o: in function `greet()':
party.cpp:(.text+0x0): multiple definition of `greet()'; main.o:main.cpp:(.text+0x0): first defined here
collect2: error: ld returned 1 exit status
```

<details>
<summary>A strong answer</summary>

`#pragma once` works inside one source file at a time: it stops `main.cpp` from getting the header twice. But each source file is compiled on its own, so each one still gets a copy of `greet`. That makes two definitions, and the linker is the first to see both.

Fix one: leave only the declaration in the header ([`code/interview/fix_split/greet.hpp`](code/interview/fix_split/greet.hpp)), and move the body into [`greet.cpp`](code/interview/fix_split/greet.cpp):

```
$ g++ -std=c++23 -c main.cpp party.cpp greet.cpp
$ g++ -std=c++23 -o app main.o party.o greet.o
$ ./app
Hello!
Hello!
Hello!
```

Fix two: mark the function `inline` ([`code/interview/fix_inline/greet.hpp`](code/interview/fix_inline/greet.hpp)):

```
$ g++ -std=c++23 -c main.cpp party.cpp
$ g++ -std=c++23 -o app main.o party.o
$ ./app
Hello!
Hello!
Hello!
```
</details>

## Next

CPP11 · CMake: Building Real Projects: one command that builds everything, and the one missing word that makes a program many times slower.
