#!/usr/bin/env bash
# CPP06's saved runs. Every command and output on screen in CPP06 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (gdb, used once to look at the stack, needs the two extra options.)
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# The copy-or-reference timings are in run_speed.sh (they depend on the machine).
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

# Run a program that crashes in a pseudo-terminal, as your terminal does: what it printed before the crash shows up,
# and then the shell's message.
crash() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    gdb --version | head -1
    script --version
} > "$here/TOOLCHAIN.txt"

build() { # name -> a session that builds with g++ and runs it
    session "g++ -std=c++23 -Wall -o $1 $1.cpp" "./$1"
}

# The cold open: a swap that swaps nothing. -Wextra too, and clang++: not one warning.
session 'g++ -std=c++23 -Wall -Wextra -o swap swap.cpp' './swap' > "$here/output_swap.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -Wextra -o swap swap.cpp' './swap' > "$here/output_swap_clang.txt"
# Why: swap worked on its own copies. And the fix: references.
build swap_inside > "$here/output_swap_inside.txt"
build swap_ref > "$here/output_swap_ref.txt"

# The parts of a function; returning early; void; a parameter only exists inside its function.
build tip > "$here/output_tip.txt"
build primes > "$here/output_primes.txt"
build card > "$here/output_card.txt"
session 'g++ -std=c++23 -Wall -o scope scope.cpp' > "$here/output_error_scope.txt"

# Declare before use: the error, then a declaration at the top.
session 'g++ -std=c++23 -Wall -o order order.cpp' > "$here/output_error_order.txt"
session 'g++ -std=c++23 -Wall -o order order_fixed.cpp' './order' > "$here/output_order_fixed.txt"

# Default arguments; overloading; an ambiguous call, and one more overload to fix it.
build tip_default > "$here/output_tip_default.txt"
build show > "$here/output_show.txt"
session 'g++ -std=c++23 -Wall -o ambiguous ambiguous.cpp' > "$here/output_error_ambiguous.txt"
session 'g++ -std=c++23 -Wall -o ambiguous ambiguous_fixed.cpp' './ambiguous' > "$here/output_ambiguous_fixed.txt"

# A path with no return: undefined behavior. g++'s build crashes on it; clang++ -O2's build prints a wrong answer.
{ session 'g++ -std=c++23 -Wall -o discount discount.cpp'; crash ./discount; } > "$here/output_discount.txt"
{ session 'clang++ -std=c++23 -stdlib=libc++ -Wall -O2 -o discount discount.cpp' './discount'; } > "$here/output_discount_clang.txt"
session 'g++ -std=c++23 -Wall -o discount discount_fixed.cpp' './discount' > "$here/output_discount_fixed.txt"

# Under the hood: a call in machine code. At -O0, arguments in registers, call, ret; at -O2, the call is gone.
dis='objdump -d -C -M intel --no-addresses --no-show-raw-insn call | sed -n "/^<add/,/ret/p; /^<five/,/ret/p"'
session 'g++ -std=c++23 -O0 -o call call.cpp' './call' 'echo $?' "$dis" > "$here/output_call_O0.txt"
session 'g++ -std=c++23 -O2 -o call call.cpp' './call' 'echo $?' "$dis" > "$here/output_call_O2.txt"

# Recursion: factorial, and the debugger's list of the calls that are waiting when n reaches 1.
build factorial > "$here/output_factorial.txt"
session 'g++ -std=c++23 -g -o factorial factorial.cpp' \
    "gdb -q -batch -ex 'break factorial if n == 1' -ex run -ex backtrace ./factorial 2>&1 | grep '^#'" \
    > "$here/output_factorial_gdb.txt"
# No base case: it calls itself until the stack is full (8 MB here, as ulimit -s says, in kilobytes).
{ session 'g++ -std=c++23 -Wall -o dive dive.cpp'; crash ./dive; session 'ulimit -s'; } > "$here/output_dive.txt"

# In older code: C's way to change the caller's variables, with pointers.
build older > "$here/output_older.txt"

# Problem time: the greatest common divisor, and a big power, both counted. -O2, as online judges build
# (the slow versions take over a billion steps).
session 'g++ -std=c++23 -O2 -o gcd_slow gcd_slow.cpp' './gcd_slow' 'g++ -std=c++23 -O2 -o gcd gcd.cpp' './gcd' > "$here/output_gcd.txt"
session 'g++ -std=c++23 -O2 -o power_slow power_slow.cpp' './power_slow' 'g++ -std=c++23 -O2 -o power power.cpp' './power' \
    > "$here/output_power.txt"

# Interview corner: one parameter by value, one by reference.
build change > "$here/output_change.txt"

# The Short: the cold open, the fix and the library's own swap, with programs and commands short enough for its cards.
mkdir short; cp "$here"/short/*.cpp short/; cd short
session 'g++ -std=c++23 -Wall -o go swap.cpp' './go' > "$here/output_short_swap.txt"
session 'g++ -std=c++23 -Wall -o go swap_ref.cpp' './go' > "$here/output_short_ref.txt"
session 'g++ -std=c++23 -Wall -o go swap_std.cpp' './go' > "$here/output_short_std.txt"
cd "$here"

rm -rf "$w"
