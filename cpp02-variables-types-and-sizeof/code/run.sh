#!/usr/bin/env bash
# CPP02's saved runs. Every command and output on screen in CPP02 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"); gdb needs the two extra flags:
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work \
#     justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# The addresses in output_memory.txt change on every run (address space layout randomization); gdb turns that off,
# so output_memory_gdb.txt's addresses repeat.
set -u
here=$(pwd)
w=$(mktemp -d)
cp -r ./*.cpp ./*.gdb errors "$w"/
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

{
    g++ --version | head -1
    clang++ --version | head -1
    gdb --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
} > "$here/TOOLCHAIN.txt"

build() { # name -> a session that builds with g++ and runs it
    session "g++ -std=c++23 -Wall -o $1 $1.cpp" "./$1"
}

build variables > "$here/output_variables.txt"
build sizes > "$here/output_sizes.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o sizes-clang sizes.cpp' './sizes-clang' > "$here/output_sizes_clang.txt"
build limits > "$here/output_limits.txt"
build char_double > "$here/output_char_double.txt"

# Where the variables live: the program prints their addresses (twice: they move), then gdb shows their bytes.
session 'g++ -std=c++23 -Wall -o memory memory.cpp' './memory' './memory' > "$here/output_memory.txt"
session 'g++ -std=c++23 -Wall -g -o memory memory.cpp' 'gdb -q -batch -x peek.gdb ./memory' > "$here/output_memory_gdb.txt"

# Initialization: = with a double quietly cuts it to an int (g++ says nothing, clang++ warns); braces refuse.
session 'g++ -std=c++23 -Wall -o truncate truncate.cpp' './truncate' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -o truncate truncate.cpp' > "$here/output_truncate.txt"
build auto > "$here/output_auto.txt"
build constants > "$here/output_constants.txt"
# constexpr under the hood: 24 * 60 * 60 is already 86400 (0x15180) in the machine code, even without -O.
session 'objdump -d -C -M intel --no-addresses --disassemble=main constants | sed -n "/<main>:/,/^$/p"' \
    > "$here/output_constants_machine_code.txt"

# Overflow: the wrap, the bits behind it, the undefined behavior, and the fix.
build overflow > "$here/output_overflow.txt"
build bits > "$here/output_bits.txt"
session 'g++ -std=c++23 -Wall -O0 -o ub ub.cpp' './ub' 'g++ -std=c++23 -Wall -O2 -o ub ub.cpp' './ub' \
    > "$here/output_ub.txt"
session 'clang++ -std=c++23 -stdlib=libc++ -Wall -O0 -o ub ub.cpp' './ub' \
    'clang++ -std=c++23 -stdlib=libc++ -Wall -O2 -o ub ub.cpp' './ub' > "$here/output_ub_clang.txt"
session 'g++ -std=c++23 -fsanitize=undefined -o overflow overflow.cpp' './overflow' > "$here/output_ubsan.txt"
build wider > "$here/output_wider.txt"

build older > "$here/output_older.txt"

# The Short: the same programs, with commands short enough for its 36 px terminal (one line each, or split with a
# backslash exactly as shown there).
session 'g++ -std=c++23 -o overflow overflow.cpp' './overflow' > "$here/output_short_overflow.txt"
session 'clang++ -std=c++23 -O0 -o ub ub.cpp' './ub' 'clang++ -std=c++23 -O2 -o ub ub.cpp' './ub' \
    > "$here/output_short_ub.txt"
ubsan_short='g++ -std=c++23 -fsanitize=undefined \
    -o overflow overflow.cpp'
session "$ubsan_short" './overflow' > "$here/output_short_ubsan.txt"

# Problem time and the interview answer.
build swap_wrong > "$here/output_swap_wrong.txt"
build swap > "$here/output_swap.txt"
build midpoint > "$here/output_midpoint.txt"
session 'g++ -std=c++23 -fsanitize=undefined -o midpoint midpoint.cpp' './midpoint' > "$here/output_midpoint_ubsan.txt"
build fixed_width > "$here/output_fixed_width.txt"

# The errors.
for e in narrowing uninitialized const_assign constexpr_runtime; do
    session "g++ -std=c++23 -Wall -o $e errors/$e.cpp" > "$here/output_error_$e.txt"
done

rm -rf "$w"
