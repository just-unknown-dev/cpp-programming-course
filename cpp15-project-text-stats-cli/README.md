# CPP15 · Project: Text Stats CLI

Episode 15 of *C++ Programming Course - Beginner to Advanced*, and the project of Act II. A command-line tool that counts lines, words and bytes, and finds the longest word and the most common ones. Its first version thinks that `light.`, `light,` and `LIGHT` are different words. What `main` is handed (`argc` and `argv`); reading a file line by line; exit codes and `stderr`; counting like `wc`; cleaning up words, with the tests first; `std::map`; sorting with a second rule; whole folders with `std::filesystem`; a planted bug that no warning and no test catches, and the sanitizers do; and a release build.

The code, its saved runs and how to reproduce them are in [`code/`](code/): start with [`code/README.md`](code/README.md).

The course playlist: https://www.youtube.com/playlist?list=PLN5YJ94dOh-s

## Build it and run it

The finished project is [`code/textstats/`](code/textstats/). It needs CMake 3.25 or newer, Ninja, GoogleTest and a compiler with C++23's `<print>` (GCC 14 or newer, for example); the course image has all of them. From inside it:

```
cmake --preset release
cmake --build build/release
build/release/textstats stories
```

```
$ build/release/textstats stories
lines    69
words    515
bytes    2719
longest  thunderstorm
     67  the
     17  and
     14  a
     11  in
     11  light
```

It takes one file or more, or whole folders. A file that isn't there, or no file at all, gives a message and the exit code 1:

```
$ build/release/textstats nowhere.txt
can't open nowhere.txt
$ echo $?
1
$ build/release/textstats
usage: textstats <file>...
$ echo $?
1
```

The tests, in the debug build and then with the sanitizers on:

```
cmake --preset debug
cmake --build build/debug
ctest --test-dir build/debug
```

```
cmake --preset sanitize
cmake --build build/sanitize
ctest --test-dir build/sanitize
```

What each file does:

| File | What it does |
|---|---|
| [`stats.hpp`](code/textstats/stats.hpp), [`stats.cpp`](code/textstats/stats.cpp) | the library: `add` reads a text and counts it, `clean_word` takes off capitals and punctuation, `top_words` sorts |
| [`main.cpp`](code/textstats/main.cpp) | the program: arguments, files, folders, messages and the report |
| [`tests/stats_test.cpp`](code/textstats/tests/stats_test.cpp) | the tests, with GoogleTest |
| [`CMakeLists.txt`](code/textstats/CMakeLists.txt) | one library, two programs |
| [`CMakePresets.json`](code/textstats/CMakePresets.json) | the presets `debug`, `sanitize` and `release` |
| [`stories/`](code/textstats/stories/) | three short stories to try it on, and `ideas.md`, which the tool skips |

What it doesn't do is listed in [`code/README.md`](code/README.md).

**What to try next:** skip the small words. Let the user ask for the top ten. Or count the letters instead of the words.

## Problem time

### 1 · Count every word

A text goes past, word by word. How would you count how often each word comes up, with what you know so far? Decide how before you look.

<details>
<summary>The first try, and why it's slow</summary>

Think of a shelf of jars: every jar has a label and a count. Walk along the shelf, and read every label until you find the right one. No such jar? Put a new one at the end. [`code/jars_walk.cpp`](code/jars_walk.cpp):

```cpp
#include <fstream>
#include <print>
#include <string>
#include <vector>

struct Jar {
    std::string label;
    int count = 0;
};

void put(std::vector<Jar>& shelf, const std::string& word) {
    for (Jar& jar : shelf) {
        if (jar.label == word) {
            ++jar.count;
            return;
        }
    }
    shelf.push_back({word, 1});
}

int main(int argc, char* argv[]) {
    std::vector<Jar> shelf;
    std::string word;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        while (in >> word) put(shelf, word);
    }
    std::println("{} jars", shelf.size());
}
```

For one short story, that's fine. For a big text (1,073,013 words, 26,615 different ones), it reads 1,250 labels per word, on average. For n words, and d different ones: up to n × d labels.
</details>

<details>
<summary>One solution: a shelf in order</summary>

`std::map` keeps its labels sorted, so it never has to read them all. `shelf[word]` finds the jar, or makes a new one that starts at 0. [`code/jars_map.cpp`](code/jars_map.cpp):

```cpp
#include <fstream>
#include <map>
#include <print>
#include <string>

int main(int argc, char* argv[]) {
    std::map<std::string, int> shelf;
    std::string word;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        while (in >> word) ++shelf[word];
    }
    std::println("{} jars", shelf.size());
}
```

Both, on the same big text ([`code/output_looks.txt`](code/output_looks.txt), counted with [`code/jars_looks.cpp`](code/jars_looks.cpp)):

```
$ ./jars_looks big.txt
1073013 words, 26615 jars
walk: 1250.0 labels per word
map: 14.6 labels per word
```

About n × log d labels, instead of n × d. The times are in [`code/output_speed_runs.txt`](code/output_speed_runs.txt).
</details>

### 2 · The longest word that nobody wrote

One more feature: the longest word. If a word is longer than the longest so far, remember it. We only want to look at it, so `longest` is a `std::string_view` ([`code/stages/3_longest_view/stats.hpp`](code/stages/3_longest_view/stats.hpp)):

```cpp
#pragma once
#include <istream>
#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace text {

struct Stats {
    long long lines = 0;
    long long words = 0;
    long long bytes = 0;
    std::string_view longest;
    std::map<std::string, int> counts;
};

struct Entry {
    std::string word;
    int count = 0;
};

// "Light," becomes "light", and "--" becomes "".
std::string clean_word(std::string word);

// Reads a whole text, and adds it to the numbers so far.
void add(Stats& stats, std::istream& in);

// The n most common words, or all if there are fewer.
std::vector<Entry> top_words(const Stats& stats,
                             std::size_t n);

}
```

It builds without a warning, with two compilers, and all four tests pass. Then we run it on the three stories, and the longest word is one that nobody ever wrote:

```
$ build/debug/textstats stories
lines    69
words    515
bytes    2719
longest  lightedem
     67  the
     17  and
     14  a
     11  in
     11  light
```

The code that uses it is in [`code/textstats/stats.cpp`](code/textstats/stats.cpp) (`add`) and [`main.cpp`](code/textstats/main.cpp) (`report`). What's wrong?

<details>
<summary>The answer</summary>

Build it with the `sanitize` preset, and run the tool itself. (The tests still pass: none of them asks for the longest word.) The rows that matter ([`code/output_sanitize.txt`](code/output_sanitize.txt) has all of them):

```
$ build/sanitize/textstats stories
...
==422==ERROR: AddressSanitizer: stack-use-after-return on address 0x73e49c7198d0 at pc 0x77e49f107094 bp 0x7ffce102a300 sp 0x7ffce1029ac0
READ of size 12 at 0x73e49c7198d0 thread T0
...
    #19 0x000000407a86 in report(text::Stats const&) /textstats/main.cpp:26
...
Address 0x73e49c7198d0 is located in stack of thread T0 at offset 208 in frame
    #0 0x0000004a2f63 in text::add(text::Stats&, std::istream&) /textstats/stats.cpp:36
...
    [192, 224) 'word' (line 46) <== Memory access at offset 208 is inside this variable
...
SUMMARY: AddressSanitizer: stack-use-after-return /textstats/main.cpp:26 in report(text::Stats const&)
...
```

A `string_view` doesn't keep the word. It's a note that says: look here, this many letters. The word was in a variable inside `add`, and `add` was already done when `report` read it. That's undefined behavior: what it prints depends on the compiler, the options and the machine.

The fix: `longest` is a `std::string`, with a copy of its own. And a new test asks for the longest word, so the bug can't come back unnoticed:

```
$ ctest --test-dir build/sanitize
...
4/5 Test #4: Add.RemembersTheLongestWord ......   Passed    0.04 sec
...
100% tests passed, 0 tests failed out of 5
...
$ build/sanitize/textstats stories
...
longest  thunderstorm
...
```
</details>

### Act II review 1 · The lost function

`main.cpp` needs `minutes(int)`, and `minutes.cpp` has it. Why does the linker say `undefined reference`? A hint: look at the object file with `nm -C`. The files are in [`code/review/1_link/`](code/review/1_link/):

```cpp
#include <print>

int minutes(int hours);

int main() {
    std::println("a day has {} minutes", minutes(24));
}
```

```cpp
static int minutes(int hours) {
    return hours * 60;
}
```

```
$ g++ -std=c++23 -o day main.cpp minutes.cpp
/usr/bin/ld: /tmp/ccIClUSe.o: in function `main':
main.cpp:(.text+0xe): undefined reference to `minutes(int)'
collect2: error: ld returned 1 exit status
```

<details>
<summary>One solution</summary>

`static` in front of a function means: for this file only. `nm` shows it with a small `t`:

```
$ g++ -std=c++23 -c minutes.cpp
$ nm -C minutes.o
0000000000000000 t minutes(int)
```

Without `static`, every file can call it ([`code/review/1_link/minutes_fixed.cpp`](code/review/1_link/minutes_fixed.cpp)):

```
$ g++ -std=c++23 -o day main.cpp minutes_fixed.cpp
$ ./day
a day has 1440 minutes
```
</details>

### Act II review 2 · Three files

Split [`code/review/2_header/one_file.cpp`](code/review/2_header/one_file.cpp) into `temperature.hpp`, `temperature.cpp` and `main.cpp`, with a namespace:

```cpp
#include <print>

double to_fahrenheit(double celsius) {
    return celsius * 9 / 5 + 32;
}

double to_celsius(double fahrenheit) {
    return (fahrenheit - 32) * 5 / 9;
}

int main() {
    std::println("{:.1f}", to_fahrenheit(21.5));
    std::println("{:.1f}", to_celsius(70.7));
}
```

<details>
<summary>One solution</summary>

[`code/review/2_header/solution/`](code/review/2_header/solution/):

```cpp
#pragma once

namespace temperature {
    double to_fahrenheit(double celsius);
    double to_celsius(double fahrenheit);
}
```

```cpp
#include "temperature.hpp"

double temperature::to_fahrenheit(double celsius) {
    return celsius * 9 / 5 + 32;
}

double temperature::to_celsius(double fahrenheit) {
    return (fahrenheit - 32) * 5 / 9;
}
```

```cpp
#include "temperature.hpp"
#include <print>

int main() {
    std::println("{:.1f}", temperature::to_fahrenheit(21.5));
    std::println("{:.1f}", temperature::to_celsius(70.7));
}
```

```
$ g++ -std=c++23 -Wall -o two main.cpp temperature.cpp
$ ./two
70.7
21.5
```
</details>

### Act II review 3 · Its CMakeLists.txt

Build your answer to number 2 with CMake: a library, a program, C++23, warnings on.

<details>
<summary>One solution</summary>

[`code/review/3_cmake/CMakeLists.txt`](code/review/3_cmake/CMakeLists.txt). Put it next to the three files from number 2:

```cmake
cmake_minimum_required(VERSION 3.25)
project(weather LANGUAGES CXX)

add_library(temperature temperature.cpp)
target_include_directories(temperature PUBLIC .)
target_compile_features(temperature PUBLIC cxx_std_23)
target_compile_options(temperature PRIVATE -Wall -Wextra)

add_executable(weather main.cpp)
target_link_libraries(weather PRIVATE temperature)
```

```
$ cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > /dev/null
$ cmake --build build
[1/4] Building CXX object CMakeFiles/temperature.dir/temperature.cpp.o
[2/4] Linking CXX static library libtemperature.a
[3/4] Building CXX object CMakeFiles/weather.dir/main.cpp.o
[4/4] Linking CXX executable weather
$ ./build/weather
70.7
21.5
```
</details>

### Act II review 4 · The search that misses

This program looks for each of its own numbers, and should print `0 1 2 3 4 5`. It says that half of them aren't there. Find out why with a debugger, not by reading. [`code/review/4_debug/search.cpp`](code/review/4_debug/search.cpp):

```cpp
#include <print>
#include <vector>

// The index of wanted in a sorted list, or -1.
int find(const std::vector<int>& list, int wanted) {
    int low = 0;
    int high = static_cast<int>(list.size()) - 1;
    while (low < high) {
        const int middle = low + (high - low) / 2;
        if (list[middle] == wanted) return middle;
        if (list[middle] < wanted) low = middle + 1;
        else high = middle - 1;
    }
    return -1;
}

int main() {
    const std::vector<int> list = {2, 3, 5, 7, 11, 13};
    for (int n : list) std::print("{} ", find(list, n));
    std::println("");
}
```

```
$ g++ -std=c++23 -g -o search search.cpp
$ ./search
0 -1 2 -1 4 -1 
```

<details>
<summary>One solution</summary>

Stop at `return -1`, and look at `low` and `high`: they're equal. One number is still left to check, and the loop has already ended. `low < high` should be `low <= high` ([`code/review/4_debug/search_fixed.cpp`](code/review/4_debug/search_fixed.cpp)):

```
$ g++ -std=c++23 -g -o search search_fixed.cpp
$ ./search
0 1 2 3 4 5 
```
</details>

### Act II review 5 · Roman numerals

14 is XIV. Write the tests for `roman(int)` before you write the function.

<details>
<summary>One solution</summary>

The tests, [`code/review/5_test/roman_test.cpp`](code/review/5_test/roman_test.cpp):

```cpp
#include "roman.hpp"
#include <gtest/gtest.h>
#include <vector>

struct Card {
    int n;
    std::string expected;
};

TEST(Roman, WholeDeck) {
    const std::vector<Card> cards = {
        {1, "I"},       {3, "III"},    {4, "IV"},
        {9, "IX"},      {14, "XIV"},   {40, "XL"},
        {90, "XC"},     {400, "CD"},   {944, "CMXLIV"},
        {2026, "MMXXVI"}, {3999, "MMMCMXCIX"},
    };
    for (const Card& c : cards) {
        EXPECT_EQ(roman(c.n), c.expected) << c.n;
    }
}
```

Then the function, [`code/review/5_test/roman.cpp`](code/review/5_test/roman.cpp) (the header is [`roman.hpp`](code/review/5_test/roman.hpp)):

```cpp
#include "roman.hpp"
#include <vector>

std::string roman(int n) {
    const std::vector<int> values = {
        1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
    const std::vector<std::string> letters = {
        "M", "CM", "D", "CD", "C", "XC", "L", "XL",
        "X", "IX", "V", "IV", "I"};
    std::string result;
    for (std::size_t i = 0; i < values.size(); ++i) {
        while (n >= values[i]) {
            result += letters[i];
            n -= values[i];
        }
    }
    return result;
}
```

```
$ g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest
$ ./tests --gtest_brief=1
Running main() from ./googletest/src/gtest_main.cc
[==========] 1 test from 1 test suite ran. (0 ms total)
[  PASSED  ] 1 test.
```
</details>

### Act II review 6 · Right, and still wrong

Built with `-O2`, this program finds the longest run of equal numbers, and prints the right answer. It still has a bug. Let a sanitizer find it. (Without `-O2`, GCC's library may stop it first: its own checks are on in a build without optimization.) [`code/review/6_sanitize/runs.cpp`](code/review/6_sanitize/runs.cpp):

```cpp
#include <print>
#include <vector>

// The longest run of equal numbers: 1 4 4 4 2 has 3.
int longest_run(const std::vector<int>& numbers) {
    int best = 0;
    int length = 1;
    for (std::size_t i = 0; i < numbers.size(); ++i) {
        if (numbers[i] == numbers[i + 1]) {
            ++length;
        } else {
            length = 1;
        }
        if (length > best) best = length;
    }
    return best;
}

int main() {
    std::println("{}", longest_run({1, 4, 4, 4, 2}));
}
```

```
$ g++ -std=c++23 -O2 -o runs runs.cpp
$ ./runs
3
```

<details>
<summary>One solution</summary>

```
$ g++ -std=c++23 -O1 -g -fsanitize=address,undefined -o runs runs.cpp
$ ./runs 2>&1 | grep -E "ERROR|runs.cpp"
==733==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7c0599be0054 at pc 0x000000403ac4 bp 0x7ffe03a2efa0 sp 0x7ffe03a2ef98
    #0 0x000000403ac3 in longest_run(std::vector<int, std::allocator<int> > const&) /review/6_sanitize/runs.cpp:9
    #1 0x000000403ee1 in main /review/6_sanitize/runs.cpp:20
    #7 0x000000403db4 in main /review/6_sanitize/runs.cpp:20
SUMMARY: AddressSanitizer: heap-buffer-overflow /review/6_sanitize/runs.cpp:9 in longest_run(std::vector<int, std::allocator<int> > const&)
```

Line 9 compares each number with the next one, and the last number has no next one: `numbers[i + 1]` reads past the end. Compare with the one before it instead, and skip that for the first number ([`code/review/6_sanitize/runs_fixed.cpp`](code/review/6_sanitize/runs_fixed.cpp)):

```cpp
#include <print>
#include <vector>

// The longest run of equal numbers: 1 4 4 4 2 has 3.
int longest_run(const std::vector<int>& numbers) {
    int best = 0;
    int length = 0;
    for (std::size_t i = 0; i < numbers.size(); ++i) {
        if (i > 0 && numbers[i] == numbers[i - 1]) {
            ++length;
        } else {
            length = 1;
        }
        if (length > best) best = length;
    }
    return best;
}

int main() {
    std::println("{}", longest_run({1, 4, 4, 4, 2}));
}
```

```
$ g++ -std=c++23 -O1 -g -fsanitize=address,undefined -o runs runs_fixed.cpp
$ ./runs
3
```
</details>

### Act II review 7 · Find

Write a tool that prints every line with a word in it, with the file's name and the line number. Exit code 0 if it found something, 1 if it didn't, 2 if something went wrong.

<details>
<summary>One solution</summary>

[`code/review/7_find/find.cpp`](code/review/7_find/find.cpp):

```cpp
#include <fstream>
#include <print>
#include <string>

// find WORD FILE...: prints every line that contains WORD.
// Exit code: 0 if there was one, 1 if not, 2 for a mistake.
int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::println(stderr, "usage: find <word> <file>...");
        return 2;
    }
    const std::string wanted = argv[1];
    bool found = false;
    for (int i = 2; i < argc; ++i) {
        std::ifstream in{argv[i]};
        if (!in) {
            std::println(stderr, "can't open {}", argv[i]);
            return 2;
        }
        std::string line;
        for (int number = 1; std::getline(in, line); ++number) {
            if (line.find(wanted) == std::string::npos) continue;
            std::println("{}:{}: {}", argv[i], number, line);
            found = true;
        }
    }
    return found ? 0 : 1;
}
```

```
$ g++ -std=c++23 -Wall -o find find.cpp
$ ./find radio /textstats/stories/lighthouse.txt
/textstats/stories/lighthouse.txt:13: The rain was so loud that Mara couldn't hear the radio. The
/textstats/stories/lighthouse.txt:19: map, no radio. Three men looked into the black and saw
$ echo $?
0
$ ./find submarine /textstats/stories/lighthouse.txt
$ echo $?
1
$ ./find radio nowhere.txt
can't open nowhere.txt
$ echo $?
2
```
</details>

## Interview corner

**Walk me through a project you've built. What does it do? What happens when the input gets big? And how do you know that it works?** Try answering out loud in thirty seconds, about this one or one of your own.

<details>
<summary>A strong answer</summary>

Start with one sentence. Then the parts, one decision, and how you know that it works. For this tool:

"My tool counts the words in text files, and prints the most common ones. A library does the counting, and a small program handles files and messages, so I can test the library without any files.

One decision was how to count. For n words and d different ones, a vector takes up to n × d labels. A map takes about n × log d. The tool reads one line at a time, so its memory grows with the different words, not with the size of the file.

The tests were green, and the sanitizers still found a view that outlived its string. So now there's a test for that, too."
</details>

## Next

CPP16 · Stack, Heap & Memory Layout: why is this struct 24 bytes?
