#!/usr/bin/env bash
# CPP05's saved runs. Every command and output on screen in CPP05 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`), and the input is typed
# after a short pause, so the saved run shows the prompt, then what was typed, exactly as a terminal does.
# The prime timings are in run_speed.sh (they depend on the machine).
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

# The cold open: an unsigned countdown never stops (head cuts it off after 8 lines). -Wextra catches it (g++ only;
# clang++ says nothing), and the fix.
session 'g++ -std=c++23 -Wall -o countdown countdown.cpp' './countdown | head -n 8' > "$here/output_countdown.txt"
session 'g++ -std=c++23 -Wall -Wextra -o countdown countdown.cpp' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o countdown countdown.cpp' > "$here/output_countdown_warn.txt"
# The countdown again without head, stopped with Ctrl+C: byte 3 typed into the pseudo-terminal after 0.3 s. Only the
# first 5 rows and the last ones before "^C" are kept (thousands scroll past), with a line that says how many are left out.
g++ -std=c++23 -Wall -o countdown countdown.cpp
{ sleep 0.3; printf '\003'; sleep 0.3; } | script -qfec ./countdown /dev/null | tr -d '\r' > ctrl_c.txt
{ echo '$ ./countdown'; awk '/\^C/ { print n; exit } { n = NR }' ctrl_c.txt > n.txt; read -r n < n.txt
  head -n 5 ctrl_c.txt; echo "[... $((n - 7)) more rows ...]"; sed -n "$((n - 1)),$((n + 1))p" ctrl_c.txt; echo; } > "$here/output_ctrl_c.txt"
session 'g++ -std=c++23 -Wall -o countdown countdown_fixed.cpp' './countdown' > "$here/output_countdown_fixed.txt"

# while, for, do-while, range-for.
build liftoff > "$here/output_liftoff.txt"
# The same countdown as a for loop: the same output (cmp says nothing when two files match).
build liftoff_for > "$here/output_liftoff_for.txt"
session './liftoff > while.txt' './liftoff_for > for.txt' 'cmp while.txt for.txt && echo same output' > "$here/output_liftoff_same.txt"
build squares > "$here/output_squares.txt"
build fizzbuzz > "$here/output_fizzbuzz.txt"
# A for loop's counter belongs to the loop: using it afterwards doesn't compile.
session 'g++ -std=c++23 -Wall -o scope scope.cpp' > "$here/output_error_scope.txt"
{ session 'g++ -std=c++23 -Wall -o pick pick.cpp'; typed ./pick 7 0 2; } > "$here/output_pick.txt"
build scores > "$here/output_scores.txt"
# A read as the condition: read numbers until the input ends.
session 'g++ -std=c++23 -Wall -o total total.cpp' 'echo 4 8 15 16 23 42 | ./total' > "$here/output_total.txt"

# break and continue; nested loops; off by one.
build jumps > "$here/output_jumps.txt"
build table > "$here/output_table.txt"
build offbyone > "$here/output_offbyone.txt"
# A stray semicolon: the for loop has an empty body, and the block runs once, after it (both compilers warn).
session 'g++ -std=c++23 -Wall -o semicolon semicolon.cpp' './semicolon' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o semicolon semicolon.cpp' > "$here/output_semicolon.txt"

# Under the hood: the loop in sum_to, in machine code: g++ -O0 (a compare and a jump back), clang++ -O2 (no loop).
dis='objdump -d -C -M intel --no-addresses --no-show-raw-insn sum_to.o | sed -n "/<sum_to(int)>:/,\$p"'
session 'g++ -std=c++23 -O0 -c sum_to.cpp' "$dis" > "$here/output_sum_to_O0.txt"
session 'clang++ -std=c++23 -O2 -c sum_to.cpp' "$dis" > "$here/output_sum_to_clang_O2.txt"

# In older code: an index loop with i++, and C++20's std::views::iota.
build older > "$here/output_older.txt"

# Problem time: sum of digits (and the negative-number trap), is it prime, star patterns.
{ session 'g++ -std=c++23 -Wall -o digits digits.cpp'; typed ./digits 1234; typed ./digits 9045; typed ./digits -1234; } \
    > "$here/output_digits.txt"
{ session 'g++ -std=c++23 -Wall -o digits digits_fixed.cpp'; typed ./digits -1234; } > "$here/output_digits_fixed.txt"
{ session 'g++ -std=c++23 -Wall -o prime prime.cpp'; typed ./prime 97; typed ./prime 91; typed ./prime 2; typed ./prime 1; } \
    > "$here/output_prime.txt"
{ session 'g++ -std=c++23 -Wall -o triangle triangle.cpp'; typed ./triangle 4; } > "$here/output_triangle.txt"
{ session 'g++ -std=c++23 -Wall -o pyramid pyramid.cpp'; typed ./pyramid 4; } > "$here/output_pyramid.txt"

# Interview corner: how many times does the inner line run?
build count > "$here/output_count.txt"

# The Short: the cold open and its fix, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o go countdown.cpp' './go | head -n 8' > "$here/output_short_countdown.txt"
session 'g++ -std=c++23 -o go countdown_fixed.cpp' './go' > "$here/output_short_fixed.txt"
session 'g++ -std=c++23 -Wextra -o go countdown.cpp' > "$here/output_short_warn.txt"

rm -rf "$w"
