#!/usr/bin/env bash
# CPP03's saved runs. Every command and output on screen in CPP03 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# Programs that read the keyboard run in a real terminal (a pseudo-terminal, through `script`), and the input is typed
# after a short pause, so the saved run shows the prompt, then what was typed, exactly as a terminal does.
# The timings (speed/run_speed.sh, output_speed*.txt) depend on the machine.
set -u
here=$(pwd)
w=$(mktemp -d)
cp ./*.cpp "$w"/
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

# The cold open and its fix.
build score > "$here/output_score.txt"
build score_fixed > "$here/output_score_fixed.txt"
build casts > "$here/output_casts.txt"

# Arithmetic: the five operators, negative numbers, and dividing by zero (typed in, so the compiler can't see it).
build arith > "$here/output_arith.txt"
build negative > "$here/output_negative.txt"
{ session 'g++ -std=c++23 -Wall -o divzero divzero.cpp'; typed ./divzero 4; typed ./divzero 0; } > "$here/output_divzero.txt"

# Precedence, the shortcuts, ++ and --, and modifying a variable twice in one expression (both compilers warn).
build precedence > "$here/output_precedence.txt"
build compound > "$here/output_compound.txt"
build incr > "$here/output_incr.txt"
session 'g++ -std=c++23 -Wall -o unsequenced unsequenced.cpp' './unsequenced' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o unsequenced unsequenced.cpp' './unsequenced' > "$here/output_unsequenced.txt"

# Output: std::println's format specs, then a receipt.
build formats > "$here/output_formats.txt"
build receipt > "$here/output_receipt.txt"

# Input: >> stops at a space; a word where a number should be; getline's leftover newline, and the fix.
{ session 'g++ -std=c++23 -Wall -o greet greet.cpp'; typed ./greet 21 'Ada Lovelace'; typed ./greet twenty; } \
    > "$here/output_greet.txt"
{ session 'g++ -std=c++23 -Wall -o getline_trap getline_trap.cpp'; typed ./getline_trap 21; } > "$here/output_getline_trap.txt"
{ session 'g++ -std=c++23 -Wall -o getline getline.cpp'; typed ./getline 21 'Ada Lovelace'; } > "$here/output_getline.txt"

# In older code: printf, cout with <iomanip>, and the C-style cast.
build older > "$here/output_older.txt"

# Problem time: seconds to h:m:s (the first try, then the fix); odd or even (and the precedence bug g++ warns about).
{ session 'g++ -std=c++23 -Wall -o hms_first hms_first.cpp'; typed ./hms_first 3725; } > "$here/output_hms_first.txt"
{ session 'g++ -std=c++23 -Wall -o hms hms.cpp'; typed ./hms 3725; typed ./hms 86399; } > "$here/output_hms.txt"
build parity > "$here/output_parity.txt"
build parity_bug > "$here/output_parity_bug.txt"

# Interview corner: i++ and ++i on an int compile to the same machine code, with and without optimization.
dis='objdump -d -C -M intel --no-addresses --no-show-raw-insn incr_asm.o | sed -n "/<post(int&)>:/,\$p"'
session 'g++ -std=c++23 -O2 -c incr_asm.cpp' "$dis" > "$here/output_incr_asm_O2.txt"
session 'g++ -std=c++23 -O0 -c incr_asm.cpp' "$dis" > "$here/output_incr_asm_O0.txt"

# The Short: the cold open and its fix, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o score score.cpp' './score' > "$here/output_short_score.txt"
session 'g++ -std=c++23 -o fixed score_fixed.cpp' './fixed' > "$here/output_short_fixed.txt"

rm -rf "$w"
