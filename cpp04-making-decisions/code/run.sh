#!/usr/bin/env bash
# CPP04's saved runs. Every command and output on screen in CPP04 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`), and the input is typed
# after a short pause, so the saved run shows the prompt, then what was typed, exactly as a terminal does.
set -u
here=$(pwd)
w=$(mktemp -d)
cp ./*.cpp errors/*.cpp "$w"/
cd "$w"

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Run a program in a pseudo-terminal and type the given lines into it, one every half second.
typed() { # command, then the lines to type
    local cmd=$1; shift
    printf '$ %s\n' "$cmd"
    { for l in "$@"; do sleep 0.5; printf '%s\n' "$l"; done; sleep 0.5; } | script -qfec "$cmd" /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

build() { # name -> a session that builds with g++ and runs it
    session "g++ -std=c++23 -Wall -o $1 $1.cpp" "./$1"
}

# The cold open: = instead of ==, built without warnings, so every guess wins. Then -Wall catches it (both
# compilers), and the fix.
{ session 'g++ -std=c++23 -o guess guess.cpp'; typed ./guess 3; typed ./guess 100; } > "$here/output_guess.txt"
session 'g++ -std=c++23 -Wall -o guess guess.cpp' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o guess guess.cpp' > "$here/output_guess_warn.txt"
{ session 'g++ -std=c++23 -Wall -o guess guess_fixed.cpp'; typed ./guess 3; typed ./guess 7; } > "$here/output_guess_fixed.txt"

# Without braces, an if guards one statement: the indented `return 1;` always runs (both compilers warn). The fix.
{ session 'g++ -std=c++23 -Wall -o braces braces.cpp' 'clang++ -std=c++23 -stdlib=libc++ -Wall -o braces braces.cpp'
  typed ./braces 12; typed ./braces 30; } > "$here/output_braces.txt"
{ session 'g++ -std=c++23 -Wall -o braces braces_fixed.cpp'; typed ./braces 12; typed ./braces 30; } > "$here/output_braces_fixed.txt"

# if / else if / else, and why the order of the branches matters.
{ session 'g++ -std=c++23 -Wall -o ticket ticket.cpp'; typed ./ticket 8; typed ./ticket 30; typed ./ticket 70; } \
    > "$here/output_ticket.txt"
{ session 'g++ -std=c++23 -Wall -o ticket_order ticket_order.cpp'; typed ./ticket_order 8; } > "$here/output_ticket_order.txt"

# Comparisons give a bool; 0.1 + 0.2 == 0.3 is false. And, or, not.
build compare > "$here/output_compare.txt"
build ride > "$here/output_ride.txt"

# Short-circuiting: the zero check first guards the division; swapped, 0 people crashes.
{ session 'g++ -std=c++23 -Wall -o slices slices.cpp'; typed ./slices 4; typed ./slices 0; } > "$here/output_slices.txt"
{ session 'g++ -std=c++23 -Wall -o slices_swapped slices_swapped.cpp'; typed ./slices_swapped 0; } \
    > "$here/output_slices_swapped.txt"

# An if with an initializer (C++17): `left` lives only in the if and its else.
{ session 'g++ -std=c++23 -Wall -o leftover leftover.cpp'; typed ./leftover 4; typed ./leftover 5; } > "$here/output_leftover.txt"

# Checking that a read worked (episode 3's "twenty").
{ session 'g++ -std=c++23 -Wall -o checked checked.cpp'; typed ./checked 21; typed ./checked twenty; } > "$here/output_checked.txt"

# switch: a menu; the missing break (g++ warns with -Wextra); grouped cases; a switch on a double doesn't compile.
{ session 'g++ -std=c++23 -Wall -o menu menu.cpp'; typed ./menu 2; typed ./menu 9; } > "$here/output_menu.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -o menu menu_nobreak.cpp'; typed ./menu 1; } > "$here/output_menu_nobreak.txt"
{ session 'g++ -std=c++23 -Wall -o vowel vowel.cpp'; typed ./vowel e; typed ./vowel z; } > "$here/output_vowel.txt"
session 'g++ -std=c++23 -Wall -o switch_double switch_double.cpp' > "$here/output_error_switch_double.txt"

# The conditional operator.
build ternary > "$here/output_ternary.txt"

# Under the hood: an if in machine code. g++ -O0 compares and jumps; g++ -O2 uses a conditional move, no jump.
dis='objdump -d -C -M intel --no-addresses --no-show-raw-insn bigger.o | sed -n "/<bigger(int, int)>:/,\$p"'
session 'g++ -std=c++23 -O0 -c bigger.cpp' "$dis" > "$here/output_bigger_O0.txt"
session 'g++ -std=c++23 -O2 -c bigger.cpp' "$dis" > "$here/output_bigger_O2.txt"

# In older code: an int as a condition, and the Yoda condition (the typo it turns into an error).
build older > "$here/output_older.txt"
session 'g++ -std=c++23 -Wall -o yoda_typo yoda_typo.cpp' > "$here/output_error_yoda_typo.txt"

# Problem time: FizzBuzz for one number (the first try checks 3 first), and leap years (the first try checks 4 only).
{ session 'g++ -std=c++23 -Wall -o fizz_first fizz_first.cpp'; typed ./fizz_first 9; typed ./fizz_first 10; typed ./fizz_first 15; } \
    > "$here/output_fizz_first.txt"
{ session 'g++ -std=c++23 -Wall -o fizzbuzz fizzbuzz.cpp'; typed ./fizzbuzz 15; typed ./fizzbuzz 9; typed ./fizzbuzz 10; typed ./fizzbuzz 7; } \
    > "$here/output_fizzbuzz.txt"
{ session 'g++ -std=c++23 -Wall -o leap_first leap_first.cpp'; typed ./leap_first 2024; typed ./leap_first 1900; } \
    > "$here/output_leap_first.txt"
{ session 'g++ -std=c++23 -Wall -o leap leap.cpp'; typed ./leap 2024; typed ./leap 1900; typed ./leap 2000; typed ./leap 2026; } \
    > "$here/output_leap.txt"

# Interview corner: 5 > 4 > 3 is false, and both compilers warn.
session 'g++ -std=c++23 -Wall -o chain chain.cpp' './chain' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o chain chain.cpp' > "$here/output_chain.txt"

# The Short: the cold open, with commands short enough for its 36 px terminal.
{ session 'g++ -std=c++23 -o guess guess.cpp'; typed ./guess 3; typed ./guess 100; } > "$here/output_short_guess.txt"
{ session 'g++ -std=c++23 -Wall -o guess guess.cpp'; } > "$here/output_short_warn.txt"
{ session 'g++ -std=c++23 -o guess guess_fixed.cpp'; typed ./guess 3; typed ./guess 7; } > "$here/output_short_fixed.txt"

rm -rf "$w"
