#!/usr/bin/env bash
# CPP13's saved runs. Every command and output on screen in CPP13 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each step is copied to its own folder under /cpp13 (inside the container) and built there, so the commands read exactly
# as on screen: `*.cpp` is the test file and the code it tests. GoogleTest 1.16 is Debian's libgtest-dev, built for
# g++'s standard library, so everything here is built with g++.
# Programs that crash run in a real terminal (a pseudo-terminal, through `script`), so the saved run has the messages
# in the order a terminal shows them, and the shell's "Aborted" line.
# The speed comparison is in run_speed.sh (it depends on the machine). The milliseconds GoogleTest prints change too.
set -u
export GTEST_COLOR=no
here=$(pwd)
w=/cpp13
rm -rf "$w"
mkdir "$w"

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# One command in a pseudo-terminal.
in_terminal() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

# A fresh folder with the given files in it; later calls replace files of the same name.
step() { # folder, then the files
    local d="$w/$1"; shift
    mkdir -p "$d"
    (cd "$here" && cp "$@" "$d"/)
    cd "$d"
}

build='g++ -std=c++23 -Wall -o tests *.cpp -lgtest_main -lgtest'

{
    g++ --version | head -1
    cmake --version | head -1
    printf 'ninja %s\n' "$(ninja --version)"
    gcov --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' libgtest-dev
    script --version
} > "$here/TOOLCHAIN.txt"

# The cold open: three checks by hand, and then the fourth.
step hand hand_checks.cpp
session 'g++ -std=c++23 -Wall -Wextra -o hand_checks hand_checks.cpp' './hand_checks' > "$here/output_hand_checks.txt"

# The same checks with assert: it stops at the first failure, and doesn't say what biggest gave back.
step asserts asserts.cpp biggest/biggest.hpp biggest/biggest.cpp
{ session 'g++ -std=c++23 -Wall -o asserts asserts.cpp biggest.cpp'; in_terminal ./asserts; } > "$here/output_asserts.txt"

# GoogleTest: red (biggest starts from 0), then green (it starts from the first number).
step biggest biggest/biggest.hpp biggest/biggest.cpp biggest/biggest_test.cpp
session "$build" './tests' 'echo $?' > "$here/output_red.txt"
session './tests --gtest_list_tests' > "$here/output_list.txt"
step biggest biggest_fixed/biggest.cpp
session "$build" './tests' 'echo $?' > "$here/output_green.txt"

# The same project with CMake and CTest: green, then with the first biggest.cpp again: red.
rm tests
step biggest biggest_fixed/CMakeLists.txt
session 'cmake -B build -G Ninja' > "$here/output_configure.txt"
session 'cmake --build build' 'ctest --test-dir build' 'echo $?' > "$here/output_ctest.txt"
step biggest biggest/biggest.cpp
session 'cmake --build build' 'ctest --test-dir build' 'echo $?' > "$here/output_ctest_red.txt"

# EXPECT_ goes on after a failure, ASSERT_ leaves the test.
step expect digits/digits.hpp digits/expect_test.cpp
{ session "$build"; in_terminal ./tests; } > "$here/output_expect.txt"
step assert digits/digits.hpp digits/assert_test.cpp
{ session "$build"; in_terminal ./tests; } > "$here/output_assert.txt"
# Zero has one digit, and a while loop never runs for it: a do-while does.
step assert digits/fixed/digits.hpp
session "$build" './tests --gtest_brief=1' > "$here/output_digits_fixed.txt"

# The whole deck, as a table, and the empty list (EXPECT_DEATH: the assert must stop the program).
step deck biggest/biggest.hpp biggest_deck/biggest.cpp biggest_deck/biggest_test.cpp
session "$build" './tests' > "$here/output_deck.txt"

# Which card catches which bug? Wrong versions of biggest, every card on its own: "bug card exit-status" (0 = passed,
# 1 = failed). neighbour is the pinned comment's quiz: no card catches it.
step bugs biggest/biggest.hpp bugs/cards_test.cpp bugs/from_zero.cpp bugs/from_minus_1000.cpp bugs/from_one.cpp \
    bugs/stops_early.cpp bugs/neighbour.cpp
for bug in from_zero from_minus_1000 from_one stops_early neighbour; do
    g++ -std=c++23 -Wall -o cards cards_test.cpp "$bug.cpp" -lgtest_main -lgtest
    for card in NormalList OneNumber AllTheSame AllNegative BiggestFirst BiggestLast SmallestInt; do
        ./cards --gtest_filter="Card.$card" > /dev/null 2>&1
        printf '%s %s %s\n' "$bug" "$card" "$?"
    done
done > "$here/output_grid.txt"

# Doubles: equal, or close enough.
step doubles doubles_test.cpp
session "$build" './tests' > "$here/output_doubles.txt"

# Problem time, test first: is it an anagram? (--gtest_brief=1 prints only what fails, and the total.)
run='./tests --gtest_brief=1'
step anagram anagram/anagram.hpp anagram/anagram_test.cpp anagram/1_stub/anagram.cpp
session "$build" "$run" > "$here/output_anagram_1_stub.txt"
step anagram anagram/2_sorted/anagram.cpp
session "$build" "$run" > "$here/output_anagram_2_sorted.txt"
step anagram anagram/3_count/anagram.cpp
session "$build" "$run" > "$here/output_anagram_3_count.txt"
step anagram anagram/4_leftovers/anagram.cpp
session "$build" "$run" > "$here/output_anagram_4_leftovers.txt"

# Every line of that version was tested: gcov counts how often each line ran.
session 'g++ -std=c++23 --coverage -o tests *.cpp -lgtest_main -lgtest' "$run" 'gcov -r tests-anagram.gcda' \
    > "$here/output_coverage.txt"
cp anagram.cpp.gcov "$here/output_coverage_lines.txt"
rm -f ./*.gc*

# A million random pairs against the slow, sorted version: it finds a bug that no card did. For other seeds, how many
# pairs did it take?
step random anagram/anagram.hpp anagram/4_leftovers/anagram.cpp anagram/random/slow.hpp anagram/random/slow.cpp \
    anagram/random/random_test.cpp
session "$build" "$run" > "$here/output_random_red.txt"
step seeds anagram/anagram.hpp anagram/4_leftovers/anagram.cpp anagram/random/slow.hpp anagram/random/slow.cpp \
    anagram/random/seeds.cpp
g++ -std=c++23 -O2 -Wall -o seeds ./*.cpp && ./seeds > "$here/output_seeds.txt"

# The pair it found becomes a card. That card is red with the bug, and green with the fix.
step anagram anagram/5_fixed/anagram_test.cpp
session "$build" "$run" > "$here/output_anagram_5_red.txt"
step anagram anagram/5_fixed/anagram.cpp
session "$build" "$run" > "$here/output_anagram_5_fixed.txt"
step random anagram/5_fixed/anagram.cpp
session "$build" './tests' > "$here/output_random_green.txt"

# Interview corner: a table and a loop, with no framework.
step position position_checks.cpp
session 'g++ -std=c++23 -Wall -o checks position_checks.cpp' './checks' > "$here/output_position.txt"

# The Short.
step short short/three.cpp short/four.cpp short/fixed.cpp
session 'g++ -std=c++23 -o t three.cpp -lgtest_main -lgtest' './t --gtest_brief=1' > "$here/output_short_three.txt"
session 'g++ -std=c++23 -o t four.cpp -lgtest_main -lgtest' './t --gtest_brief=1' > "$here/output_short_four.txt"
session 'g++ -std=c++23 -o t fixed.cpp -lgtest_main -lgtest' './t --gtest_brief=1' > "$here/output_short_fixed.txt"

rm -rf "$w"
