#!/usr/bin/env bash
# CPP18's saved runs. Every command and output on screen in CPP18 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizer.) Each program is copied to a scratch folder, /cpp18, and built there, so
# the commands read exactly as on screen. Programs that crash or print a sanitizer report run in a real terminal (a
# pseudo-terminal, through `script`), so their messages land where they do for you.
# best.cpp, local.cpp, older.cpp and quiz/longer.cpp have undefined behavior on purpose: another compiler, version,
# machine or day can print something else. Addresses and process numbers in the reports change from run to run.
# There are no timings in this episode.
set -u
here=$(pwd)
w=/cpp18
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp quiz/*.cpp "$w"/
cp -r errors short "$w"/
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

# Run a program in a pseudo-terminal, as your terminal does: what it printed shows up, then its crash message or report.
# A real terminal shows the reports in color; here the colors are off, so the saved text has no color codes in it.
export ASAN_OPTIONS=color=never UBSAN_OPTIONS=color=never
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

CLANG='clang++ -std=c++23 -stdlib=libc++'
dis() { # object file, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s>:/,/^\$/p"' "$1" "$2"
}

# The cold open: the better of two scores: 55 without optimization and 0 with it.
session 'g++ -std=c++23 -o best best.cpp' './best' > "$here/output_best_O0.txt"
session 'g++ -std=c++23 -O2 -o best best.cpp' './best' > "$here/output_best_O2.txt"
# clang++ prints 55 both times: the same bug, and nothing to see.
session "$CLANG -o best best.cpp" './best' "$CLANG -O2 -o best best.cpp" './best' > "$here/output_best_clang.txt"
# The warnings that were there all along, and the sanitizer's report.
session 'g++ -std=c++23 -Wall -Wextra -o best best.cpp' > "$here/output_best_warn.txt"
session "$CLANG -o best best.cpp 2>&1 | grep warning:" > "$here/output_best_warn_clang.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o best best.cpp'; tty_run ./best; } > "$here/output_best_asan.txt"
# With -O2, g++ doesn't even do the addition: the number it prints is a zero (printf, for short machine code).
session 'g++ -std=c++23 -O2 -o best_printf best_printf.cpp' './best_printf' "$(dis best_printf main)" \
    > "$here/output_best_asm_O2.txt"
# The fix: keep a copy. Every build, both compilers, and the sanitizer.
{
    session 'g++ -std=c++23 -Wall -Wextra -o best best_fixed.cpp' './best' \
        'g++ -std=c++23 -Wall -Wextra -O2 -o best best_fixed.cpp' './best' \
        "$CLANG -O2 -o best best_fixed.cpp" './best' 'g++ -std=c++23 -g -fsanitize=address -o best best_fixed.cpp'
    tty_run ./best
} > "$here/output_best_fixed.txt"

# A reference is a second name; it can't be moved, it needs something to name, and there's no null reference.
session 'g++ -std=c++23 -o nickname nickname.cpp' './nickname' > "$here/output_nickname.txt"
session 'g++ -std=c++23 -Wall -Wextra -o not_moved not_moved.cpp' './not_moved' > "$here/output_not_moved.txt"
session 'g++ -std=c++23 -o where where.cpp' './where' > "$here/output_where.txt"
session 'g++ -std=c++23 -Wall -Wextra -o moved moved.cpp' './moved' > "$here/output_moved.txt"
cd errors
session 'g++ -std=c++23 -c unborn.cpp' > "$here/output_error_unborn.txt"
session 'g++ -std=c++23 -c nothing.cpp' > "$here/output_error_nothing.txt"

# const: a promise the compiler checks, about one name.
session 'g++ -std=c++23 -c readonly.cpp' > "$here/output_error_readonly.txt"
session 'g++ -std=c++23 -c temporary.cpp' > "$here/output_error_temporary.txt"
session 'g++ -std=c++23 -c padlocks.cpp' > "$here/output_error_padlocks.txt"
session 'g++ -std=c++23 -c travel.cpp' > "$here/output_error_travel.txt"
session 'g++ -std=c++23 -c local.cpp' > "$here/output_error_local.txt"
cd ..
session 'g++ -std=c++23 -Wall -Wextra -o view view.cpp' './view' > "$here/output_view.txt"
session 'g++ -std=c++23 -Wall -Wextra -o show show.cpp' './show' > "$here/output_show.txt"

# A reference to a local: both compilers warn. g++'s program crashes, clang++'s prints whatever is there now.
{ session 'g++ -std=c++23 -o local local.cpp'; tty_run ./local; } > "$here/output_local_gcc.txt"
session "$CLANG -o local local.cpp" './local' './local' './local' > "$here/output_local_clang.txt"
session 'g++ -std=c++23 -c local.cpp 2> /dev/null' "$(dis local.o 'with_bonus(int)')" > "$here/output_local_asm.txt"
session 'g++ -std=c++23 -Wall -Wextra -o local local_fixed.cpp' './local' > "$here/output_local_fixed.txt"

# A temporary bound directly to a const reference lives on: 45 in every build, and the sanitizer has nothing to say.
{
    session 'g++ -std=c++23 -Wall -Wextra -o direct direct.cpp' './direct' \
        'g++ -std=c++23 -O2 -o direct direct.cpp' './direct' \
        "$CLANG -O2 -o direct direct.cpp" './direct' 'g++ -std=c++23 -g -fsanitize=address -o direct direct.cpp'
    tty_run ./direct
} > "$here/output_direct.txt"

# Handing back a reference to something that lives on; auto makes a copy, auto& doesn't.
{ session 'g++ -std=c++23 -Wall -Wextra -g -fsanitize=address -o best_of best_of.cpp'; tty_run ./best_of; } > "$here/output_best_of.txt"
session 'g++ -std=c++23 -Wall -Wextra -o autos autos.cpp' './autos' > "$here/output_autos.txt"
session 'g++ -std=c++23 -o loops loops.cpp' './loops' > "$here/output_loops.txt"

# Under the hood: a pointer, a const reference and a plain reference, the same three instructions, with both compilers.
all_three='objdump -d -C -M intel --no-addresses --no-show-raw-insn params.o | sed -n "/^<by_pointer/,\$p"'
session 'g++ -std=c++23 -O2 -c params.cpp' "$all_three" > "$here/output_params_asm.txt"
session "$CLANG -O2 -c params.cpp" "$all_three" > "$here/output_params_asm_clang.txt"

# In older code: const_cast on something that really is const. One variable, two values.
session 'g++ -std=c++23 -Wall -Wextra -O2 -o older older.cpp' './older' > "$here/output_older.txt"
session 'g++ -std=c++23 -Wall -Wextra -o older older.cpp' './older' "$CLANG -O2 -o older older.cpp" './older' \
    > "$here/output_older_builds.txt"
session 'g++ -std=c++23 -c same_type.cpp && echo the same type' > "$here/output_same_type.txt"

# Problem time: five declarations (who can change the number, who can point somewhere else), and three calls to longer.
session 'g++ -std=c++23 -c declarations.cpp' > "$here/output_quiz_declarations.txt"
session 'g++ -std=c++23 -c switch.cpp' > "$here/output_quiz_switch.txt"
session 'g++ -std=c++23 -Wall -Wextra -o longer longer.cpp' './longer' > "$here/output_quiz_longer_gcc.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o longer longer.cpp'; tty_run ./longer; } > "$here/output_quiz_longer_asan.txt"
{ session 'g++ -std=c++23 -Wall -Wextra -g -fsanitize=address -o longer longer_fixed.cpp'; tty_run ./longer; } \
    > "$here/output_quiz_longer_fixed.txt"

# The Short: commands short enough for its 36 px terminal.
cd short
session 'g++ -std=c++23 -Wall -Wextra \
  -o best reference.cpp' './best' > "$here/output_short_reference.txt"
session 'g++ -std=c++23 -Wall -Wextra \
  -o best pointer.cpp' './best' > "$here/output_short_pointer.txt"

cd /
rm -rf "$w"
