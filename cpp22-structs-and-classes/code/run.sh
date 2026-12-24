#!/usr/bin/env bash
# CPP22's saved runs. Every command and output on screen in CPP22 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizer.) Each program is copied to a scratch folder, /cpp22, and built there,
# so the commands read exactly as on screen. Programs that crash or stop run in a real terminal (a pseudo-terminal,
# through `script`), so the last message lands after the program's own lines, as it does for you.
# Dividing an int by zero is undefined behavior: another compiler, option or machine can do something else.
# The addresses in output_which.txt change from run to run. There are no timings in this episode.
set -u
here=$(pwd)
w=/cpp22
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp ./*.c errors/*.cpp kind/*.cpp quiz/*.cpp "$w"/
cp -r split "$w"/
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

# Run a program in a pseudo-terminal. The sanitizer's colors are off, so the saved text has no color codes in it.
export UBSAN_OPTIONS=color=never
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev libgtest-dev
    script --version
} > "$here/TOOLCHAIN.txt"

GCC='g++ -std=c++23 -Wall -Wextra'
CLANG='clang++ -std=c++23 -stdlib=libc++'
dis() { # object file, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s>:/,/^\$/p"' "$1" "$2"
}

# Three quarters of a cake, then a zero at the bottom that nobody stops. The crash comes four lines later. Where it
# happens (UBSan names line 9), and what other builds do with the same zero.
{ session "$GCC -o cake cake.cpp"; tty_run ./cake; } > "$here/output_cake.txt"
{ session 'g++ -std=c++23 -g -fsanitize=undefined -o cake cake.cpp'; tty_run ./cake; } > "$here/output_cake_ubsan.txt"
{ session "$CLANG -O2 -o cake cake.cpp"; tty_run ./cake; } > "$here/output_cake_clang_O2.txt"
{
    for build in 'g++' 'g++ -O1' 'g++ -O2' 'clang++' 'clang++ -O1' 'clang++ -O2'; do
        case $build in clang*) lib='-stdlib=libc++' ;; *) lib='' ;; esac
        $build -std=c++23 $lib -o cake cake.cpp
        printf '%s | %s\n' "$build" "$(script -qfec ./cake /dev/null < /dev/null | tr -d '\r' | tail -n 1)"
    done
} > "$here/output_cake_builds.txt"

# percent moves into the struct. `this` is the address of the object before the dot. A function without const can't be
# called on a const object (clang++'s message, then g++'s), and one with const can't write to a member.
session "$GCC -o member member.cpp" './member' > "$here/output_member.txt"
session "$GCC -o which which.cpp" './which' > "$here/output_which.txt"
session "$CLANG -o looks looks.cpp" > "$here/output_looks.txt"
session 'g++ -std=c++23 -o looks looks.cpp' > "$here/output_looks_gcc.txt"
session 'g++ -std=c++23 -c writes.cpp' > "$here/output_writes.txt"

# Half a cake and two quarters aren't equal, if you only compare the members.
session "$GCC -o half half.cpp" './half' > "$here/output_half.txt"

# The members behind a lock: writing to one from main doesn't compile.
session 'g++ -std=c++23 -o locked locked.cpp' > "$here/output_locked.txt"

# The constructor: it checks the bottom and shortens. Then the party again: the zero is stopped where it happens, and
# with zero over four, everything runs.
session "$GCC -o entrance entrance.cpp" './entrance' > "$here/output_entrance.txt"
{ session "$GCC -o party party.cpp"; tty_run ./party; } > "$here/output_party.txt"
{ session "$GCC -o party party_fixed.cpp"; tty_run ./party; } > "$here/output_party_fixed.txt"

# struct or class: change that one word, and the member is private. Write public (or private) yourself, and the two
# words make the same program: the same machine code, byte for byte.
session "$CLANG -o cake cake_struct.cpp" './cake' > "$here/output_kind_struct.txt"
session "$CLANG -o cake cake_class.cpp" > "$here/output_kind_class.txt"
session "$CLANG -o cake cake_public.cpp" './cake' > "$here/output_kind_public.txt"
session 'g++ -std=c++23 -o cake_struct cake_struct.cpp' 'g++ -std=c++23 -o cake_class cake_public.cpp' \
    'objcopy -O binary -j .text cake_struct struct.text' 'objcopy -O binary -j .text cake_class class.text' \
    'cmp struct.text class.text && echo same machine code' > "$here/output_kind_same.txt"

# A point needs no lock. A setter that checks nothing is an open door.
session "$GCC -o point point.cpp" './point' > "$here/output_point.txt"
{ session "$GCC -o setter setter.cpp"; tty_run ./setter; } > "$here/output_setter.txt"

# Under the hood: functions take no room in the object, and a member function is an ordinary function that gets the
# object's address. The same function written with a pointer has the same machine code.
session "$GCC -o size size.cpp" './size' > "$here/output_size.txt"
session 'g++ -std=c++23 -O1 -c caller.cpp' "$(dis caller.o 'cake_percent()')" > "$here/output_caller_asm.txt"
session 'g++ -std=c++23 -O1 -c call.cpp' "$(dis call.o 'Fraction::percent() const')" \
    "$(dis call.o 'percent_of(Fraction const\*)')" > "$here/output_call_asm.txt"
session 'g++ -std=c++23 -O2 -c call.cpp' "$(dis call.o 'Fraction::percent() const')" \
    "$(dis call.o 'percent_of(Fraction const\*)')" > "$here/output_call_asm_O2.txt"

# Two traps: the semicolon after the closing brace, and a function that hands out a reference to a private member.
session 'g++ -std=c++23 -o semicolon semicolon.cpp' > "$here/output_semicolon.txt"
{ session "$GCC -o backdoor backdoor.cpp"; tty_run ./backdoor; } > "$here/output_backdoor.txt"
session "$CLANG -o backdoor backdoor_closed.cpp" > "$here/output_backdoor_closed.txt"

# In older code: C, where the object's address is an ordinary first argument.
session 'gcc -std=c17 -Wall -o older older.c' './older' > "$here/output_older.txt"

# The whole type in two files: a header and a source file. A first main, the sums, and the tests.
cd split
session "$GCC -o cake main.cpp fraction.cpp" './cake' > "$here/output_split.txt"
session "$GCC -o sum sum.cpp fraction.cpp" './sum' > "$here/output_sum.txt"
session 'g++ -std=c++23 -o tests fraction_test.cpp fraction.cpp -lgtest_main -lgtest' './tests' > "$here/output_tests.txt"
cd ..

# Problem time: a clock that shows 25:61, and one that can't.
session "$GCC -o clock clock_open.cpp" './clock' > "$here/output_clock_open.txt"
{ session "$GCC -o clock clock.cpp"; tty_run ./clock; } > "$here/output_clock.txt"

# The Short: struct, class, and class with public, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o cake cake_struct.cpp' './cake' > "$here/output_short_struct.txt"
session 'g++ -std=c++23 -o cake cake_class.cpp' > "$here/output_short_class.txt"
session 'g++ -std=c++23 -o cake cake_public.cpp' './cake' > "$here/output_short_public.txt"
session 'g++ -std=c++23 -o cake cake_private.cpp' > "$here/output_short_private.txt"

cd /
rm -rf "$w"
