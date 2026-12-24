#!/usr/bin/env bash
# CPP24's saved runs. Every command and output on screen in CPP24 comes from the files this writes (the timings: run_speed.sh).
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizer.) Each program is copied to a scratch folder, /cpp24, and built there, so the
# commands read exactly as on screen.
# backup.cpp, restore.cpp, quiz/board.cpp and short/crash.cpp delete the same memory twice, and restore_self.cpp reads memory
# that nobody has written to, all on purpose: that's undefined behavior, so another compiler, option or machine can do something
# else. The number after "and again:" in output_restore_self*.txt changes from run to run, and so do the addresses in the reports.
set -u
export ASAN_OPTIONS=color=never
here=$(pwd)
w=/cpp24
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp ./*.hpp errors/*.cpp quiz/*.cpp short/*.cpp "$w"/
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

# Run a program in a pseudo-terminal, so its own lines come out before a crash message or the sanitizer's report, as they do
# for you.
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

GCC='g++ -std=c++23 -Wall -Wextra'
CLANG='clang++ -std=c++23 -stdlib=libc++'
ASAN='g++ -std=c++23 -g -fsanitize=address'

# A copy that's right: C++ writes it, member by member.
session "$GCC -o player player.cpp" './player' > "$here/output_player.txt"

# The backup that isn't one: g++ without optimization, with it, the sanitizer, and four builds side by side. Then the two
# warnings that -Wall and -Wextra leave out.
{ session "$GCC -o backup backup.cpp"; tty_run ./backup; } > "$here/output_backup.txt"
{ session 'g++ -std=c++23 -O2 -o backup backup.cpp'; tty_run ./backup; } > "$here/output_backup_O2.txt"
session 'nm -C backup | grep -c "operator new\[\]"' 'nm -C backup | grep -c "operator delete\[\]"' > "$here/output_backup_O2_calls.txt"
{ session "$ASAN -o backup backup.cpp"; tty_run ./backup; } > "$here/output_backup_asan.txt"
for build in 'g++' 'g++ -O2' 'clang++' 'clang++ -O2'; do
    case $build in clang*) lib='-stdlib=libc++' ;; *) lib='' ;; esac
    $build -std=c++23 $lib -o backup backup.cpp
    printf '%s | %s\n' "$build" "$(tty_run ./backup | tail -n +2 | paste -sd '|' | sed 's/|/ | /g')"
done > "$here/output_backup_builds.txt"
session 'g++ -std=c++23 -Wall -Wextra -Wdeprecated-copy-dtor -o backup backup.cpp' > "$here/output_backup_warnings.txt"
session "$CLANG -Wall -Wextra -Wdeprecated-copy-dtor -o backup backup.cpp" > "$here/output_backup_warnings_clang.txt"

# The copy constructor; and the same one with its parameter by value.
session "$GCC -o backup backup_deep.cpp" './backup' > "$here/output_backup_deep.txt"
{ session "$ASAN -o backup backup_deep.cpp"; tty_run ./backup; } > "$here/output_backup_deep_asan.txt"
session "$CLANG -c by_value.cpp" > "$here/output_by_value.txt"
session 'g++ -std=c++23 -c by_value.cpp' > "$here/output_by_value_gcc.txt"

# The other equals sign. Nobody wrote an assignment yet: it crashes again, and this time -Wextra knows why.
{ session 'g++ -std=c++23 -o restore restore.cpp'; tty_run ./restore; } > "$here/output_restore.txt"
session "$GCC -o restore restore.cpp" 'g++ -std=c++23 -Wall -o restore restore.cpp' > "$here/output_restore_warnings.txt"
{ session "$ASAN -o restore restore.cpp"; tty_run ./restore; } > "$here/output_restore_asan.txt"

# The first try loses the old locker. The second one gives it back first, and then can't find it: three runs, three numbers.
session "$GCC -o restore restore_leak.cpp" './restore' > "$here/output_restore_leak.txt"
{ session "$ASAN -o restore restore_leak.cpp"; tty_run ./restore; } > "$here/output_restore_leak_asan.txt"
session "$GCC -o restore restore_self.cpp" './restore' './restore' './restore' > "$here/output_restore_self.txt"
{ session "$ASAN -o restore restore_self.cpp"; tty_run ./restore; } > "$here/output_restore_self_asan.txt"

# Copy and swap: the whole class. Then the same main with a vector inside, and a class that can't be copied.
session "$GCC -o scores scores.cpp" './scores' > "$here/output_scores.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address,undefined -o scores scores.cpp'; tty_run ./scores; } > "$here/output_scores_asan.txt"
session "$GCC -o scores scores_vector.cpp" './scores' > "$here/output_scores_vector.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address,undefined -o scores scores_vector.cpp'; tty_run ./scores; } > "$here/output_scores_vector_asan.txt"
session 'g++ -std=c++23 -c no_copy.cpp' > "$here/output_no_copy.txt"

# The talking type, with a line for being copied. Copies nobody asked for, and the same program without them.
for p in noisy greet greet_ref; do
    session "$GCC -o $p $p.cpp" "./$p" > "$here/output_$p.txt"
done

# Under the hood: the copy that C++ writes, for our first Scores and for a level with a thousand ints. And clang's view of a Scores.
session 'g++ -std=c++23 -O2 -o bytes bytes.cpp' \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn bytes | sed -n "/^<copy_.*>:/,/^\$/p"' > "$here/output_bytes_asm.txt"
session "$CLANG -O2 -o bytes bytes.cpp" \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn bytes | sed -n "/^<copy_.*>:/,/^\$/p"' > "$here/output_bytes_asm_clang.txt"
session "$CLANG -Xclang -fdump-record-layouts -fsyntax-only bytes.cpp | grep -A 5 '0 | class Scores'" > "$here/output_bytes_layout.txt"

# In older code: private, and not defined. From main, the compiler stops it; from inside the class, the linker does.
session 'g++ -std=c++23 -c older.cpp' > "$here/output_older.txt"
session 'g++ -std=c++23 -o older older_inside.cpp' > "$here/output_older_inside.txt"

# Problem time: a board that a copy writes on, and two ways to fix it. Then two push_backs, and how many copies they make.
{ session "$GCC -o board board.cpp"; tty_run ./board; } > "$here/output_board.txt"
{ session "$ASAN -o board board.cpp"; tty_run ./board; } > "$here/output_board_asan.txt"
session "$GCC -o board board_fixed.cpp" './board' > "$here/output_board_fixed.txt"
{ session "$ASAN -o board board_fixed.cpp"; tty_run ./board; } > "$here/output_board_fixed_asan.txt"
session "$GCC -o board board_string.cpp" './board' > "$here/output_board_string.txt"
session "$GCC -o pushes pushes.cpp" './pushes' > "$here/output_pushes.txt"
session "$CLANG -o pushes pushes.cpp" './pushes' > "$here/output_pushes_clang.txt"
session "$GCC -o pushes pushes_reserve.cpp" './pushes' > "$here/output_pushes_reserve.txt"

# The Short, with commands short enough for its 36 px terminal.
{ session 'g++ -std=c++23 -Wall -o crash crash.cpp'; tty_run ./crash; } > "$here/output_short_crash.txt"
session 'g++ -std=c++23 -Wall -o fixed fixed.cpp' './fixed' > "$here/output_short_fixed.txt"

cd /
rm -rf "$w"
