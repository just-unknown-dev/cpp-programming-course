#!/usr/bin/env bash
# CPP25's saved runs. Every command and output on screen in CPP25 comes from the files this writes (the timings: run_speed.sh).
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizer.) Each program is copied to a scratch folder, /cpp25, and built there, so the
# commands read exactly as on screen.
# archive_forgot.cpp deletes the same memory twice, on purpose: that's undefined behavior, so another compiler, option or
# machine can do something else. What's left in a string after it was moved from is up to the library. The addresses in
# output_same_block.txt and in the sanitizer's report change from run to run.
set -u
export ASAN_OPTIONS=color=never
here=$(pwd)
w=/cpp25
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp ./*.hpp quiz/*.cpp short/*.cpp "$w"/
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
    clang-tidy --version | sed -n 's/^ *//; 1p'
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

GCC='g++ -std=c++23 -Wall -Wextra'
CLANG='clang++ -std=c++23 -stdlib=libc++'
ASAN='g++ -std=c++23 -g -fsanitize=address'
BOTH='g++ -std=c++23 -g -fsanitize=address,undefined'

# Two strings, the same std::move, two results. With both compilers, and a checker that does say something.
session "$GCC -o two_strings two_strings.cpp" './two_strings' > "$here/output_two_strings.txt"
session "$CLANG -Wall -Wextra -o two_strings two_strings.cpp" './two_strings' > "$here/output_two_strings_clang.txt"
session "clang-tidy --quiet --checks='-*,performance-move-const-arg' two_strings.cpp -- -std=c++23 -stdlib=libc++ 2>/dev/null" > "$here/output_two_strings_tidy.txt"

# Who may take? Two functions with one name, and four calls.
session "$GCC -o take take.cpp" './take' > "$here/output_take.txt"

# The archive: CPP24's class with std::move (it still copies), with a move constructor, and with one that forgets a line.
session "$GCC -o archive archive_label.cpp" './archive' > "$here/output_archive_label.txt"
session "$GCC -o archive archive.cpp" './archive' > "$here/output_archive.txt"
{ session "$ASAN -o archive archive.cpp"; tty_run ./archive; } > "$here/output_archive_asan.txt"
{ session "$GCC -o archive archive_forgot.cpp"; tty_run ./archive; } > "$here/output_archive_forgot.txt"
{ session 'g++ -std=c++23 -O2 -o archive archive_forgot.cpp'; tty_run ./archive; } > "$here/output_archive_forgot_O2.txt"
{ session "$ASAN -o archive archive_forgot.cpp"; tty_run ./archive; } > "$here/output_archive_forgot_asan.txt"

# All five functions, and none of them.
session "$GCC -o scores scores.cpp" './scores' > "$here/output_scores.txt"
{ session "$BOTH -o scores scores.cpp"; tty_run ./scores; } > "$here/output_scores_asan.txt"
session "$GCC -o scores scores_vector.cpp" './scores' > "$here/output_scores_vector.txt"
{ session "$BOTH -o scores scores_vector.cpp"; tty_run ./scores; } > "$here/output_scores_vector_asan.txt"
session "$GCC -o same_block same_block.cpp" './same_block' > "$here/output_same_block.txt"

# The talking type: moved, copied into a bigger block, moved into it, built in place, and moved out of a function.
for p in noisy grow_maybe grow winner winner_moved team_empty team; do
    session "$GCC -o $p $p.cpp" "./$p" > "$here/output_$p.txt"
done
session "$CLANG -Wall -Wextra -o grow_maybe grow_maybe.cpp" './grow_maybe' > "$here/output_grow_maybe_clang.txt"
session "$CLANG -Wall -Wextra -o grow grow.cpp" './grow' > "$here/output_grow_clang.txt"

# Under the hood: a function that only says std::move, a move, and a copy. And two lines each from the library's own unique_ptr.
session 'g++ -std=c++23 -O2 -o machine machine.cpp' \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn machine | sed -n "/^<[a-z]*_[a-z]*(.*Scores.*)>:/,/^\$/p"' > "$here/output_machine.txt"
session "$CLANG -O2 -o machine machine.cpp" \
    'objdump -d -C -M intel --no-addresses --no-show-raw-insn machine | sed -n "/^<[a-z]*_[a-z]*(.*Scores.*)>:/,/^\$/p"' > "$here/output_machine_clang.txt"
session "grep -hE '^ +unique_ptr\((const )?unique_ptr&&?\) = ' /usr/local/include/c++/16*/bits/unique_ptr.h | sort -u" > "$here/output_unique_ptr.txt"

# In older code: an output parameter and a swap. And today.
session "$GCC -o older older.cpp" './older' > "$here/output_older.txt"
session "$GCC -o newer newer.cpp" './newer' > "$here/output_newer.txt"

# Problem time: a board without moves, with them, and with a string. Then six lines: which ones move?
session "$GCC -o board board.cpp" './board' > "$here/output_board.txt"
session "$GCC -o board board_moves.cpp" './board' > "$here/output_board_moves.txt"
{ session "$BOTH -o board board_moves.cpp"; tty_run ./board; } > "$here/output_board_moves_asan.txt"
session "$GCC -o board board_string.cpp" './board' > "$here/output_board_string.txt"
session "$GCC -o calls calls.cpp" './calls' > "$here/output_calls.txt"
session "$CLANG -Wall -Wextra -o calls calls.cpp" './calls' > "$here/output_calls_clang.txt"

# The Short, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -Wall -o strings strings.cpp' './strings' > "$here/output_short_strings.txt"

cd /
rm -rf "$w"
