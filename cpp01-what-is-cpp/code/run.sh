#!/usr/bin/env bash
# CPP01's saved runs. Every command and output on screen in CPP01 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# Each program is copied to a scratch folder and built there, so the commands read exactly as on screen.
# The timings in output_speed.txt change from run to run: re-check the episode's numbers after re-running.
set -u
here=$(pwd)
w=$(mktemp -d)
cp -r ./*.cpp errors speed "$w"/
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
    python3 --version
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
} > "$here/TOOLCHAIN.txt"

session 'g++ -std=c++23 -Wall -o hello hello.cpp' './hello' 'echo $?' > "$here/output_hello.txt"

session 'clang++ -std=c++23 -stdlib=libc++ -Wall -o hello-clang hello.cpp' './hello-clang' \
    > "$here/output_hello_clang.txt"

session 'wc -l hello.cpp' \
    'g++ -std=c++23 -Wall -save-temps -o hello hello.cpp' \
    'wc -l hello.ii hello.s' \
    'ls -l hello.cpp hello.ii hello.s hello.o hello' \
    'file hello' \
    'g++ -std=c++23 -E -P hello.cpp | grep -c .' \
    'clang++ -std=c++23 -stdlib=libc++ -E hello.cpp | wc -l' \
    > "$here/output_stages.txt"

session 'objdump -d -C -M intel --no-addresses --disassemble=main hello | sed -n "/<main>:/,/^$/p"' \
    > "$here/output_main_machine_code.txt"

session 'head -c 4 hello | od -A n -t x1 -c' > "$here/output_elf_magic.txt"

session 'g++ -std=c++23 -Wall -o hello_cout hello_cout.cpp' './hello_cout' > "$here/output_hello_cout.txt"

session 'g++ -std=c++23 -Wall -o print_vs_println print_vs_println.cpp' './print_vs_println' \
    > "$here/output_print_vs_println.txt"

session 'g++ -std=c++23 -Wall -o name_card name_card.cpp' './name_card' > "$here/output_name_card.txt"

session 'g++ -std=c++23 -Wall -o exit_code exit_code.cpp' './exit_code' 'echo $?' './hello' 'echo $?' \
    > "$here/output_exit_code.txt"

session 'g++ -std=c++23 -Wall -o empty empty.cpp' 'g++ -std=c++23 -Wall -o hello_cout hello_cout.cpp' \
    'g++ -std=c++23 -Wall -o hello hello.cpp' 'ls -l empty hello_cout hello' \
    > "$here/output_sizes.txt"

# The speed race (output_speed.txt) is timed separately by speed/run_speed.sh, so re-running this file never
# changes the episode's timings.

# Last, because a failed build deletes ./hello.
for e in missing_semicolon missing_include misspelled_main; do
    session "g++ -std=c++23 -Wall -o hello errors/$e.cpp" > "$here/output_error_$e.txt"
done

# The Short: the preprocessor's line count, straight from a pipe (needs ./hello.cpp only).
# The Clang command is split with a backslash so it fits the Short's 36 px terminal, exactly as shown there.
clang_short='clang++ -std=c++23 -stdlib=libc++ \
    -E hello.cpp | wc -l'
session 'wc -l hello.cpp' 'g++ -std=c++23 -E hello.cpp | wc -l' "$clang_short" > "$here/output_short.txt"

# How many different header files #include <print> opens (g++ -H lists each one it opens, indented by depth).
session "g++ -std=c++23 -H -fsyntax-only hello.cpp 2>&1 | awk '/^\\./ {print \$2}' | sort -u | wc -l" \
    > "$here/output_headers.txt"
# Every header in the order g++ opens it, one dot per nesting level (the Short's header cascade).
session "g++ -std=c++23 -H -fsyntax-only hello.cpp 2>&1 | grep '^\\.'" > "$here/output_header_tree.txt"

rm -rf "$w"

